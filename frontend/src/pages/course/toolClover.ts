/**
 * The content of the *trèfle fonctionnel des outils de veille* (Duale, 2010).
 *
 * Three overlapping circles: collection, analysis and sharing. A tool is written in the
 * circle of what it does, and in an overlap when it has several functions. The seven zones
 * of the drawing are below, with the place of their text.
 *
 * Positions are measured from the centre of the clover. A circle has a radius of 1.5, `x`
 * goes to the right and `y` goes down.
 */

import type { BilingualText } from '../../language/LanguageProvider'

export interface Position {
  x: number
  y: number
}

/** One circle, and the place of its name inside it. */
export interface ToolFunction {
  name: BilingualText
  centre: Position
  namePosition: Position
}

/** A part of the drawing: the tools that have exactly these functions. */
export interface CloverZone {
  functions: BilingualText
  tools: readonly BilingualText[]
  position: Position
}

export const CIRCLE_RADIUS = 1.5

/** The centres of the circles form a triangle around the centre of the clover. */
export const TOOL_FUNCTIONS: readonly ToolFunction[] = [
  {
    name: ['Collecte', 'Collection'],
    centre: { x: -0.87, y: -0.5 },
    namePosition: { x: -1.25, y: -1.5 },
  },
  {
    name: ['Analyse', 'Analysis'],
    centre: { x: 0.87, y: -0.5 },
    namePosition: { x: 1.25, y: -1.5 },
  },
  {
    name: ['Diffusion', 'Sharing'],
    centre: { x: 0, y: 1 },
    namePosition: { x: 0, y: 2.15 },
  },
]

/** The tools with one function, then with two. */
export const CLOVER_ZONES: readonly CloverZone[] = [
  {
    functions: ['Collecte', 'Collection'],
    tools: [
      ['Moteurs de recherche', 'Search engines'],
      ['Agents de recherche', 'Search agents'],
    ],
    position: { x: -1.5, y: -0.6 },
  },
  {
    functions: ['Analyse', 'Analysis'],
    tools: [
      ['Extraction de connaissances', 'Knowledge extraction'],
      ['Text mining', 'Text mining'],
    ],
    position: { x: 1.5, y: -0.6 },
  },
  {
    functions: ['Diffusion', 'Sharing'],
    tools: [
      ['Newsletters', 'Newsletters'],
      ['Wikis', 'Wikis'],
      ['Blogs', 'Blogs'],
    ],
    position: { x: 0, y: 1.45 },
  },
  {
    functions: ['Collecte et analyse', 'Collection and analysis'],
    tools: [['Classification automatique', 'Automatic classification']],
    position: { x: 0, y: -1.08 },
  },
  {
    functions: ['Collecte et diffusion', 'Collection and sharing'],
    tools: [['RSS', 'RSS']],
    position: { x: -0.92, y: 0.52 },
  },
  {
    functions: ['Analyse et diffusion', 'Analysis and sharing'],
    tools: [['Visualisation', 'Visualisation']],
    position: { x: 0.92, y: 0.52 },
  },
]

/** The middle, where the three circles meet: the place of this app. */
export const ALL_FUNCTIONS = {
  functions: ['Collecte, analyse et diffusion', 'Collection, analysis and sharing'],
  softwareName: ['Progiciel de veille :', 'Monitoring suite:'],
  appName: ['cette application', 'this app'],
  position: { x: 0, y: -0.17 },
} satisfies Record<string, BilingualText | Position>
