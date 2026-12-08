package ru.keyquest.app

import ru.keyquest.core.BattleResult

object BossPresentation {
    data class Phase(val name:String,val percent:Int,val required:Int) {
        val passed get()=percent>=required
    }
    fun countPhase(name:String,correct:Int,total:Int,required:Int):Phase {
        require(total>0&&correct in 0..total)
        return Phase(name,(100L*correct/total).toInt(),required)
    }
    fun phases(r:BattleResult):List<Phase> = buildList {
        if(r.theoryTotal>0)add(countPhase("Теория",r.theoryCorrect,r.theoryTotal,90))
        if(r.midiTotal>0)add(countPhase("Ответы на Casio",r.midiCorrect,r.midiTotal,85))
        r.performance?.let{add(Phase("Исполнительская фаза",it,85))}
    }
}
