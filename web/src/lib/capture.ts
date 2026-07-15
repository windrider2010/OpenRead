interface CoverCrop {
  sourceX: number
  sourceY: number
  sourceWidth: number
  sourceHeight: number
}

interface VideoFrameGeometry {
  videoWidth: number
  videoHeight: number
  clientWidth: number
  clientHeight: number
}

interface TargetFrameGeometry {
  left: number
  top: number
  width: number
  height: number
}

interface CaptureOptions {
  target?: HTMLElement
}

const TARGET_CROP_MARGIN_RATIO = 0.18

export function getVisibleVideoCrop(video: VideoFrameGeometry): CoverCrop {
  const sourceWidth = Math.max(1, video.videoWidth || video.clientWidth || 1280)
  const sourceHeight = Math.max(1, video.videoHeight || video.clientHeight || 720)
  const frameWidth = Math.max(1, video.clientWidth || sourceWidth)
  const frameHeight = Math.max(1, video.clientHeight || sourceHeight)

  const sourceRatio = sourceWidth / sourceHeight
  const frameRatio = frameWidth / frameHeight

  if (sourceRatio > frameRatio) {
    const croppedWidth = sourceHeight * frameRatio
    return {
      sourceX: (sourceWidth - croppedWidth) / 2,
      sourceY: 0,
      sourceWidth: croppedWidth,
      sourceHeight,
    }
  }

  if (sourceRatio < frameRatio) {
    const croppedHeight = sourceWidth / frameRatio
    return {
      sourceX: 0,
      sourceY: (sourceHeight - croppedHeight) / 2,
      sourceWidth,
      sourceHeight: croppedHeight,
    }
  }

  return {
    sourceX: 0,
    sourceY: 0,
    sourceWidth,
    sourceHeight,
  }
}

export function getTargetVideoCrop(
  video: VideoFrameGeometry,
  target: TargetFrameGeometry,
  marginRatio = TARGET_CROP_MARGIN_RATIO,
): CoverCrop {
  const visibleCrop = getVisibleVideoCrop(video)
  const clientWidth = Math.max(1, video.clientWidth)
  const clientHeight = Math.max(1, video.clientHeight)
  const safeMarginRatio = Math.max(0, marginRatio)
  const marginX = target.width * safeMarginRatio
  const marginY = target.height * safeMarginRatio
  const left = Math.max(0, target.left - marginX)
  const top = Math.max(0, target.top - marginY)
  const right = Math.min(clientWidth, target.left + target.width + marginX)
  const bottom = Math.min(clientHeight, target.top + target.height + marginY)

  if (right <= left || bottom <= top) {
    throw new Error('The word target is outside the camera preview.')
  }

  return {
    sourceX: visibleCrop.sourceX + (left / clientWidth) * visibleCrop.sourceWidth,
    sourceY: visibleCrop.sourceY + (top / clientHeight) * visibleCrop.sourceHeight,
    sourceWidth: ((right - left) / clientWidth) * visibleCrop.sourceWidth,
    sourceHeight: ((bottom - top) / clientHeight) * visibleCrop.sourceHeight,
  }
}

export function waitForVideoMetadata(video: HTMLVideoElement, timeoutMs = 5000): Promise<void> {
  if (video.readyState >= 1 && video.videoWidth > 0 && video.videoHeight > 0) {
    return Promise.resolve()
  }

  return new Promise((resolve, reject) => {
    const timeoutId = window.setTimeout(() => {
      cleanup()
      reject(new Error('The camera did not provide frame dimensions in time.'))
    }, timeoutMs)

    const cleanup = () => {
      window.clearTimeout(timeoutId)
      video.removeEventListener('loadedmetadata', handleMetadata)
      video.removeEventListener('error', handleError)
    }
    const handleMetadata = () => {
      cleanup()
      if (video.videoWidth <= 0 || video.videoHeight <= 0) {
        reject(new Error('The camera metadata did not include valid frame dimensions.'))
        return
      }
      resolve()
    }
    const handleError = () => {
      cleanup()
      reject(new Error('The camera could not load its video stream.'))
    }

    video.addEventListener('loadedmetadata', handleMetadata)
    video.addEventListener('error', handleError)
  })
}

export async function captureVideoFrame(
  video: HTMLVideoElement,
  options: CaptureOptions = {},
): Promise<Blob> {
  if (video.videoWidth <= 0 || video.videoHeight <= 0) {
    throw new Error('The camera frame is not ready yet.')
  }

  let crop = getVisibleVideoCrop(video)
  if (options.target) {
    const videoRect = video.getBoundingClientRect()
    const targetRect = options.target.getBoundingClientRect()
    crop = getTargetVideoCrop(video, {
      left: targetRect.left - videoRect.left,
      top: targetRect.top - videoRect.top,
      width: targetRect.width,
      height: targetRect.height,
    })
  }

  const canvas = document.createElement('canvas')
  canvas.width = Math.round(crop.sourceWidth)
  canvas.height = Math.round(crop.sourceHeight)
  const context = canvas.getContext('2d')
  if (!context) {
    throw new Error('Canvas rendering is not available.')
  }
  context.drawImage(
    video,
    crop.sourceX,
    crop.sourceY,
    crop.sourceWidth,
    crop.sourceHeight,
    0,
    0,
    canvas.width,
    canvas.height,
  )
  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob((blob) => {
      if (!blob) {
        reject(new Error('Unable to capture a frame from the camera preview.'))
        return
      }
      resolve(blob)
    }, 'image/jpeg', 0.92)
  })
}
