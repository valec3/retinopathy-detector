import { ref, onMounted, onBeforeUnmount } from 'vue'

/**
 * Lightweight IntersectionObserver directive/composable for smooth scroll reveals.
 * Respects prefers-reduced-motion automatically.
 */
export function useScrollReveal(options = {}) {
  const targetRef = ref(null)
  const isVisible = ref(false)
  let observer = null

  onMounted(() => {
    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches

    if (prefersReduced || !('IntersectionObserver' in window)) {
      isVisible.value = true
      return
    }

    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            isVisible.value = true
            observer?.unobserve(entry.target)
          }
        })
      },
      {
        threshold: options.threshold ?? 0.14,
        rootMargin: options.rootMargin ?? '0px 0px -40px 0px',
      }
    )

    if (targetRef.value) {
      observer.observe(targetRef.value)
    }
  })

  onBeforeUnmount(() => {
    observer?.disconnect()
  })

  return { targetRef, isVisible }
}

/**
 * Animates a numeric value smoothly from 0 to target when triggered.
 */
export function useCountUp(target, decimals = 1, duration = 1100) {
  const display = ref((0).toFixed(decimals))
  let rafId = null
  let started = false

  function start() {
    if (started) return
    started = true
    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches

    if (prefersReduced) {
      display.value = Number(target).toFixed(decimals)
      return
    }

    const startTime = performance.now()
    const tick = (now) => {
      const elapsed = now - startTime
      const progress = Math.min(elapsed / duration, 1)
      // Ease-out cubic
      const eased = 1 - Math.pow(1 - progress, 3)
      display.value = (Number(target) * eased).toFixed(decimals)
      if (progress < 1) {
        rafId = requestAnimationFrame(tick)
      } else {
        display.value = Number(target).toFixed(decimals)
      }
    }
    rafId = requestAnimationFrame(tick)
  }

  onBeforeUnmount(() => {
    if (rafId) cancelAnimationFrame(rafId)
  })

  return { display, start }
}

/**
 * Tracks mouse coordinates relative to a card for a subtle specular spotlight.
 */
export function updateSpotlight(event) {
  const el = event.currentTarget
  if (!el) return
  const rect = el.getBoundingClientRect()
  const x = event.clientX - rect.left
  const y = event.clientY - rect.top
  el.style.setProperty('--mx', `${x}px`)
  el.style.setProperty('--my', `${y}px`)
}
