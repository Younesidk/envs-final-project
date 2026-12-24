/** The archived mentions, one bar per day. Course: *chronologie*, on the long term. */

import type { DailyIndicatorView } from '../../api/types'
import { ChartFrame } from '../../charts/ChartFrame'
import { MentionsTimeline } from '../../charts/timeline/MentionsTimeline'
import { SOURCE_TYPE_LABELS, TONE_LABELS } from '../../language/labels'
import { type Say, useLanguage } from '../../language/LanguageProvider'
import type { TableColumn } from '../../ui/DataTable'
import { addUpMentions, buildDailyPeriod } from './dailyTotals'

interface DailyMentionsChartProps {
  indicators: readonly DailyIndicatorView[]
  /** The length of the axis. The days without an archive stay visible, and empty. */
  days: number
}

/** Draw the timeline. Its table is the archive itself, row by row. */
export function DailyMentionsChart({ indicators, days }: DailyMentionsChartProps) {
  const { say } = useLanguage()

  return (
    <ChartFrame
      title={say(
        'Nombre de mentions archivées par jour et par marque',
        'Archived mentions by day and brand',
      )}
      explanation={say(
        'Sources formelles et informelles réunies. Le tableau les distingue.',
        'Formal and informal sources combined. The table separates them.',
      )}
      table={{
        fileName: say('historique', 'archived-mentions'),
        rows: indicators,
        columns: buildArchiveColumns(say),
      }}
    >
      <MentionsTimeline
        points={addUpMentions(indicators)}
        {...buildDailyPeriod(days, new Date())}
      />
    </ChartFrame>
  )
}

function buildArchiveColumns(say: Say): TableColumn<DailyIndicatorView>[] {
  return [
    { header: say('Jour', 'Day'), type: 'day', readValue: (row) => row.day },
    { header: say('Marque', 'Brand'), type: 'text', readValue: (row) => row.brand },
    {
      header: say('Type de source', 'Source type'),
      type: 'text',
      readValue: (row) => say(...SOURCE_TYPE_LABELS[row.source_type]),
    },
    { header: 'Mentions', type: 'number', readValue: (row) => row.mention_count },
    {
      header: say(...TONE_LABELS.positive),
      type: 'number',
      readValue: (row) => row.positive_count,
    },
    {
      header: say(...TONE_LABELS.neutral),
      type: 'number',
      readValue: (row) => row.neutral_count,
    },
    {
      header: say(...TONE_LABELS.negative),
      type: 'number',
      readValue: (row) => row.negative_count,
    },
  ]
}
