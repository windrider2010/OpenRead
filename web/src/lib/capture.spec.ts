import { describe, expect, it } from 'vitest'

import { getTargetVideoCrop, getVisibleVideoCrop, waitForVideoMetadata } from './capture'

describe('getVisibleVideoCrop', () => {
  it('crops the left and right edges when the source is wider than the viewport', () => {
    const crop = getVisibleVideoCrop({
      videoWidth: 1920,
      videoHeight: 1080,
      clientWidth: 360,
      clientHeight: 640,
    })

    expect(crop.sourceY).toBe(0)
    expect(Math.round(crop.sourceWidth)).toBe(608)
    expect(Math.round(crop.sourceX)).toBe(656)
  })

  it('crops the top and bottom edges when the source is taller than the viewport', () => {
    const crop = getVisibleVideoCrop({
      videoWidth: 1080,
      videoHeight: 1920,
      clientWidth: 640,
      clientHeight: 360,
    })

    expect(crop.sourceX).toBe(0)
    expect(Math.round(crop.sourceHeight)).toBe(608)
    expect(Math.round(crop.sourceY)).toBe(656)
  })

  it('returns the full frame when source and viewport aspect ratios match', () => {
    const crop = getVisibleVideoCrop({
      videoWidth: 1536,
      videoHeight: 2048,
      clientWidth: 375,
      clientHeight: 500,
    })

    expect(crop).toEqual({
      sourceX: 0,
      sourceY: 0,
      sourceWidth: 1536,
      sourceHeight: 2048,
    })
  })
})

describe('getTargetVideoCrop', () => {
  it('maps the target rectangle from preview pixels into camera-source pixels', () => {
    const crop = getTargetVideoCrop(
      {
        videoWidth: 1080,
        videoHeight: 1920,
        clientWidth: 360,
        clientHeight: 640,
      },
      {
        left: 70,
        top: 284,
        width: 220,
        height: 72,
      },
      0.18,
    )

    expect(Math.round(crop.sourceX)).toBe(91)
    expect(Math.round(crop.sourceY)).toBe(813)
    expect(Math.round(crop.sourceWidth)).toBe(898)
    expect(Math.round(crop.sourceHeight)).toBe(294)
  })

  it('clamps the target margin to the visible camera frame', () => {
    const crop = getTargetVideoCrop(
      {
        videoWidth: 1000,
        videoHeight: 1000,
        clientWidth: 500,
        clientHeight: 500,
      },
      {
        left: 0,
        top: 0,
        width: 100,
        height: 50,
      },
      0.25,
    )

    expect(crop).toEqual({
      sourceX: 0,
      sourceY: 0,
      sourceWidth: 250,
      sourceHeight: 125,
    })
  })
})

describe('waitForVideoMetadata', () => {
  it('waits until the camera reports real source dimensions', async () => {
    const video = document.createElement('video')
    Object.defineProperty(video, 'videoWidth', { value: 0, configurable: true })
    Object.defineProperty(video, 'videoHeight', { value: 0, configurable: true })

    const ready = waitForVideoMetadata(video, 100)
    Object.defineProperty(video, 'videoWidth', { value: 1080, configurable: true })
    Object.defineProperty(video, 'videoHeight', { value: 1920, configurable: true })
    video.dispatchEvent(new Event('loadedmetadata'))

    await expect(ready).resolves.toBeUndefined()
  })
})
