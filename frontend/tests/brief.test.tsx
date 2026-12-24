/** Tests of the page "Note de synthèse": create a brief, choose one, read it, download it. */

import { afterEach, describe, expect, mock, spyOn, test } from 'bun:test'
import { screen, waitFor, within } from '@testing-library/react'

import type { BriefView } from '../src/api/types'
import { BRIEF, EMPTY_ANSWERS, FULL_ANSWERS, HOSTILE_EXCERPT } from './fakeAnswers'
import { answerFrom, type AnswerRequest, answerUnreachable } from './fakeApi'
import { renderPage } from './renderPage'

const BRIEF_ROUTE = '/note-de-synthese'

/** Older than `BRIEF`, about 24 hours, and it quotes a dangerous post. */
const OLD_BRIEF: BriefView = {
  id: 2,
  title: 'Ancienne note',
  period_start: '2026-12-22T08:00:00Z',
  period_end: '2026-12-23T08:00:00Z',
  created_at: '2026-12-23T08:05:00Z',
  sections: [{ heading: 'Alertes confirmées', lines: [HOSTILE_EXCERPT] }],
}

const UNKNOWN_LINE = 'Une phrase que cette version ne connaît pas.'
/** Written as the backend writes it, except for one line that has no known pattern. */
const REAL_BRIEF: BriefView = {
  ...OLD_BRIEF,
  id: 4,
  title: 'Veille sur les assistants IA : note de synthèse du 23/12/2026',
  sections: [
    {
      heading: 'La question posée',
      lines: [
        'Quels assistants gagnent la confiance du public ?',
        'Destinataire : Direction produit.',
      ],
    },
    {
      heading: "L'essentiel",
      lines: [
        'Publications collectées : 1\u00a0234.',
        'Marque la plus citée : ChatGPT, avec 48,9 % des mentions.',
        UNKNOWN_LINE,
      ],
    },
  ],
}
const TWO_BRIEFS = { ...FULL_ANSWERS, '/briefs': [BRIEF, OLD_BRIEF] }

/** An API that works for everything except one kind of request, which gets a 503. */
function refuseOnly(isRefused: (request: Parameters<AnswerRequest>[0]) => boolean): AnswerRequest {
  return (request) =>
    isRefused(request)
      ? Response.json({ detail: 'La base est arrêtée.' }, { status: 503 })
      : answerFrom(FULL_ANSWERS)(request)
}

/** Return the sheet of paper, once it is on screen. */
function findSheet(): Promise<HTMLElement> {
  return screen.findByRole('article')
}

/** Return what the sheet says, title, headings and lines, each text with its language. */
async function readSheet(): Promise<[string | null, string][]> {
  const texts = (await findSheet()).querySelectorAll<HTMLElement>('h2, h3, li')
  return [...texts].map((element) => [element.textContent, element.lang])
}

afterEach(() => {
  mock.restore()
})

describe('reading a brief', () => {
  test('the newest brief is shown by default', async () => {
    renderPage(BRIEF_ROUTE, TWO_BRIEFS)
    const sheet = within(await findSheet())
    expect(sheet.getByRole('heading', { level: 2, name: BRIEF.title })).toBeTruthy()
    expect(sheet.getByRole('heading', { level: 3, name: 'À retenir' })).toBeTruthy()
    expect(sheet.getByText('ChatGPT est la marque la plus citée.')).toBeTruthy()
  })

  test('a click on an older brief shows it, and writes it in the address', async () => {
    const { user, router } = renderPage(BRIEF_ROUTE, TWO_BRIEFS)
    const link = await screen.findByRole('link', { name: /Ancienne note/ })
    expect(link.textContent).toContain('enregistrée le 23/12/2026 à 09:05')
    expect(link.textContent).toContain('24 heures')

    await user.click(link)
    const sheet = within(await findSheet())
    expect(await sheet.findByText('Du 22/12/2026 à 09:00 au 23/12/2026 à 09:00')).toBeTruthy()
    expect(link.getAttribute('aria-current')).toBe('true')
    expect(router.state.location.search).toBe('?note=2')
  })

  test('a brief that quotes a hostile post shows it as plain text', async () => {
    renderPage(`${BRIEF_ROUTE}?note=2`, TWO_BRIEFS)
    const sheet = await findSheet()
    expect(within(sheet).getByText(HOSTILE_EXCERPT)).toBeTruthy()
    expect(sheet.querySelector('script, a')).toBeNull()
  })

  test('an address with an unknown brief says so and shows the newest', async () => {
    renderPage(`${BRIEF_ROUTE}?note=999`, TWO_BRIEFS)
    expect(await screen.findByText(/La note demandée n'existe pas/)).toBeTruthy()
    expect(within(await findSheet()).getByText(BRIEF.title)).toBeTruthy()
  })

  test('a long list starts with three briefs, and a button shows the others', async () => {
    const briefs = [9, 8, 7, 6, 5].map((id) => ({ ...BRIEF, id }))
    const { user } = renderPage(BRIEF_ROUTE, { ...FULL_ANSWERS, '/briefs': briefs })
    const list = within(await screen.findByRole('navigation', { name: 'Notes enregistrées' }))
    expect(list.getAllByRole('link')).toHaveLength(3)

    await user.click(list.getByRole('button', { name: 'Afficher les notes plus anciennes' }))
    expect(list.getAllByRole('link')).toHaveLength(5)
  })
})

describe('creating a brief', () => {
  test('the button asks for the chosen period, then shows the new brief', async () => {
    const { user, requests, router } = renderPage(`${BRIEF_ROUTE}?note=2`, TWO_BRIEFS)
    await user.selectOptions(await screen.findByLabelText('Période observée'), '7d')
    expect(await screen.findByText(/7 jours \(réglable en haut de la page\)/)).toBeTruthy()

    await user.click(screen.getByRole('button', { name: 'Créer une note' }))
    expect(await screen.findByText('La note est prête.')).toBeTruthy()
    expect(requests.find((request) => request.method === 'POST')?.body).toEqual({ hours: 168 })
    await waitFor(() => expect(router.state.location.search).toBe(`?note=${BRIEF.id}`))
  })

  test('the button says that the brief is being written, and does not start twice', async () => {
    const neverAnswers: AnswerRequest = (request) =>
      request.method === 'POST' ? new Promise(() => {}) : answerFrom(FULL_ANSWERS)(request)
    const { user, requests } = renderPage(BRIEF_ROUTE, neverAnswers)

    await user.click(await screen.findByRole('button', { name: 'Créer une note' }))
    await user.click(await screen.findByRole('button', { name: 'Rédaction de la note…' }))
    expect(requests.filter((request) => request.method === 'POST')).toHaveLength(1)
  })

  test('a failure is explained, and the brief on screen stays', async () => {
    const { user } = renderPage(
      BRIEF_ROUTE,
      refuseOnly((request) => request.method === 'POST'),
    )
    await user.click(await screen.findByRole('button', { name: 'Créer une note' }))
    expect((await screen.findByRole('alert')).textContent).toContain('La base est arrêtée.')
    expect(await findSheet()).toBeTruthy()
    expect(screen.queryByText('La note est prête.')).toBeNull()
  })
})

describe('downloading the PDF', () => {
  test('the file has the number of the brief in its name', async () => {
    const savedNames: string[] = []
    spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function (
      this: HTMLAnchorElement,
    ) {
      savedNames.push(this.download)
    })
    const { user, requests } = renderPage(`${BRIEF_ROUTE}?note=2`, TWO_BRIEFS)

    await user.click(await screen.findByRole('button', { name: 'Télécharger le PDF' }))
    await waitFor(() => expect(savedNames).toEqual(['note-de-synthese-2.pdf']))
    expect(requests.some((request) => request.route === '/briefs/2/pdf')).toBe(true)
  })

  test('a failure is explained', async () => {
    const { user } = renderPage(
      BRIEF_ROUTE,
      refuseOnly((request) => request.route.endsWith('/pdf')),
    )
    await user.click(await screen.findByRole('button', { name: 'Télécharger le PDF' }))
    expect((await screen.findByRole('alert')).textContent).toContain('La base est arrêtée.')
  })
})

describe('other states', () => {
  test('without any brief, the page says how to create the first one', async () => {
    renderPage(BRIEF_ROUTE, EMPTY_ANSWERS)
    expect(await screen.findByText('Aucune note pour le moment.')).toBeTruthy()
    expect(screen.getByText('Créez la première avec le bouton ci-dessus.')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Créer une note' })).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Télécharger le PDF' })).toBeNull()
  })

  test('a stopped API is explained once', async () => {
    renderPage(BRIEF_ROUTE, answerUnreachable)
    expect(await screen.findAllByRole('alert')).toHaveLength(1)
    expect(screen.getByText(/Impossible de joindre l'API/)).toBeTruthy()
  })

  test('the page exists in English, and says that the PDF is in French', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage(BRIEF_ROUTE, TWO_BRIEFS)
    expect(await screen.findByRole('heading', { level: 1, name: 'Summary brief' })).toBeTruthy()
    expect(await screen.findByRole('button', { name: 'Download PDF (in French)' })).toBeTruthy()
    expect(screen.getByRole('link', { name: /saved on 23\/12\/2026 at 09:05/ })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Create brief' })).toBeTruthy()
  })
})

describe('the language of a brief', () => {
  const answers = { ...FULL_ANSWERS, '/briefs': [REAL_BRIEF] }

  test('in English, everything is in English except a line that is not known', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage(BRIEF_ROUTE, answers)
    // The English of the title comes from the watch sheet, which may arrive after the brief.
    const title = 'AI assistant monitoring: summary brief, 23/12/2026'
    expect(await screen.findByRole('heading', { level: 2, name: title })).toBeTruthy()
    expect(await readSheet()).toEqual([
      [title, 'en'],
      ['The question', 'en'],
      ['Which assistants are gaining public trust?', 'en'],
      ['Prepared for: Product leadership.', 'en'],
      ['Key points', 'en'],
      ['Publications collected: 1,234.', 'en'],
      ['Most mentioned brand: ChatGPT, with 48.9% of mentions.', 'en'],
      [UNKNOWN_LINE, 'fr'],
    ])
  })

  test('in English, the list of the saved briefs has English titles', async () => {
    localStorage.setItem('veille.language', 'en')
    renderPage(BRIEF_ROUTE, { ...FULL_ANSWERS, '/briefs': [REAL_BRIEF, OLD_BRIEF] })
    const list = within(await screen.findByRole('navigation', { name: 'Saved briefs' }))
    const knownTitle = await list.findByText('AI assistant monitoring: summary brief, 23/12/2026')
    expect(knownTitle.lang).toBe('en')
    expect(list.getByText('Ancienne note').lang).toBe('fr')
  })

  test('in French, the brief is shown as the backend wrote it', async () => {
    renderPage(BRIEF_ROUTE, answers)
    const texts = await readSheet()
    expect(texts.map(([, language]) => language)).toEqual(texts.map(() => 'fr'))
    // Only the spaces change: some of them must not end a line.
    expect(texts.map(([text]) => text?.replaceAll('\u00a0', ' '))).toEqual(
      [
        REAL_BRIEF.title,
        ...REAL_BRIEF.sections.flatMap(({ heading, lines }) => [heading, ...lines]),
      ].map((text) => text.replaceAll('\u00a0', ' ')),
    )
  })
})
