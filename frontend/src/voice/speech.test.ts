// Sprachmodus Stufe 1: Tonlage-Markierungen, Stimmenwahl und Spracherkennung (ohne echten Browser).
import { describe, expect, it, vi } from 'vitest'
import { pickVoice, speechPlan, startRecognition, type BrowserRecognition } from './speech'

describe('speechPlan', () => {
  it('liest Markierungen nicht vor, sondern übersetzt sie in Sprechweise', () => {
    const plan = speechPlan('Mein Mann hat eingezahlt … *schluchzt* und jetzt das.', 'Kundin')
    expect(plan.map((s) => s.text)).toEqual(['Mein Mann hat eingezahlt …', 'und jetzt das.'])
    expect(plan[0]).toMatchObject({ rate: 1, pauseMs: 0 })
    expect(plan[1].rate).toBeLessThan(1)
    expect(plan[1].pitch).toBeLessThan(plan[0].pitch)
    expect(plan[1].pauseMs).toBeGreaterThan(0)
  })

  it('setzt Grundtonhöhe je Rolle und ignoriert unbekannte Markierungen', () => {
    expect(speechPlan('Hallo.', 'Kunde')[0].pitch).toBeLessThan(speechPlan('Hallo.', 'Kundin')[0].pitch)
    expect(speechPlan('*laut* Das reicht! *grinst* Wirklich.', 'Kunde').map((s) => s.text)).toEqual(['Das reicht!', 'Wirklich.'])
    expect(speechPlan('*leise* ja', null)[0].volume).toBeLessThan(1)
  })
})

describe('pickVoice', () => {
  const voice = (name: string, lang: string) => ({ name, lang } as SpeechSynthesisVoice)
  const voices = [voice('Google US English', 'en-US'), voice('Microsoft Katja - German', 'de-DE'), voice('Microsoft Conrad - German', 'de-DE')]

  it('wählt eine deutsche Stimme passend zur Rolle', () => {
    expect(pickVoice(voices, 'Kundin')?.name).toContain('Katja')
    expect(pickVoice(voices, 'Kunde')?.name).toContain('Conrad')
  })

  it('nimmt sonst die erste deutsche Stimme oder keine', () => {
    expect(pickVoice([voice('Deutsch', 'de-DE')], 'Kunde')?.name).toBe('Deutsch')
    expect(pickVoice([voice('Samantha', 'en-US')], 'Kundin')).toBeNull()
  })
})

describe('startRecognition', () => {
  it('meldet vorläufigen und endgültigen Text sowie das Ende mit Fehlercode', () => {
    let rec!: BrowserRecognition
    class FakeRecognition {
      lang = ''; continuous = false; interimResults = false
      onresult: BrowserRecognition['onresult'] = null
      onerror: BrowserRecognition['onerror'] = null
      onend: BrowserRecognition['onend'] = null
      start = vi.fn(); stop = vi.fn(); abort = vi.fn()
      constructor() { rec = this as unknown as BrowserRecognition }
    }
    const onText = vi.fn()
    const onEnd = vi.fn()
    startRecognition(FakeRecognition, onText, onEnd)
    expect(rec.lang).toBe('de-DE')
    const result = (transcript: string, isFinal: boolean) => Object.assign([{ transcript }], { isFinal })
    rec.onresult?.({ resultIndex: 0, results: [result('Guten Tag', true), result(' Frau Mei', false)] })
    expect(onText).toHaveBeenLastCalledWith('Guten Tag Frau Mei')
    rec.onerror?.({ error: 'not-allowed' })
    rec.onend?.()
    expect(onEnd).toHaveBeenCalledWith('not-allowed')
  })
})
