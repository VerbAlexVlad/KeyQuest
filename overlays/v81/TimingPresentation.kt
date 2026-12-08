package ru.keyquest.app

import ru.keyquest.core.TimingReport

/** The official timing report contains already calibrated played events.
 * Keep score arithmetic and match accounting unchanged.
 */
object TimingPresentation {
    fun metrics(r:TimingReport)=listOf(
        PracticeReport.Metric("Точность нот",r.pitchPercent,"Сверь клавиши и октавы с партитурой."),
        PracticeReport.Metric("Ритм",r.rhythmPercent,"Снизь темп и сыграй под метроном."),
        PracticeReport.Metric("Удержание клавиш",r.durationPercent,"Сверь длительности и моменты отпускания.")
    )
    fun expected(r:TimingReport)=r.matches.map{
        NoteTimeline.Event(it.expected.note,it.expected.startMs,it.expected.startMs+it.expected.durationMs)
    }
    fun played(r:TimingReport)=(r.matches.mapNotNull{it.played}+r.extras).map{
        NoteTimeline.Event(it.note,it.startMs,it.endMs)
    }
}
