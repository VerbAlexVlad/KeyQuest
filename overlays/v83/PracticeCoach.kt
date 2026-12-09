package ru.keyquest.app

/** Practice advice is derived from existing scores; never changes credit or XP. */
object PracticeCoach {
    data class Step(val metric:String,val score:Int,val instruction:String)
    private fun instruction(m:PracticeReport.Metric):String=when(m.name){
        "Точность нот"->"Выбери 2–4 трудные ноты. Найди их на клавиатуре, проверь октавы и сыграй три раза без ошибок."
        "Ритм"->"Простучи ритм под метроном в удобном медленном темпе, затем сыграй тот же рисунок. Не ускоряйся до трёх ровных повторов."
        "Удержание клавиш"->"Отсчитай доли вслух. Сыграй короткую фразу и отпускай каждую клавишу в момент окончания её длительности."
        "Выразительность"->"Прослушай образец упражнения, выдели нужные акценты или штрих. Повтори короткую фразу три раза, сравнивая звучание."
        "Педаль"->"Сначала сыграй без педали, затем отдельно отработай моменты нажатия и отпускания по образцу упражнения."
        else->m.advice
    }
    fun plan(metrics:List<PracticeReport.Metric>):List<Step> =
        PracticeReport.priorities(metrics).take(2).map{Step(it.name,it.score,instruction(it))}

    data class Recurring(val metric:String,val weakAttempts:Int,val examined:Int)
    fun recurring(recent:List<PracticeHistory.Attempt>):Recurring? {
        val window=recent.takeLast(3)
        if(window.size<3)return null
        val labels=listOf("Точность нот","Ритм","Удержание клавиш","Выразительность","Педаль")
        val current=window.last().values().drop(1)
        return labels.indices.filter{current[it]<85}.map{i->
            Recurring(labels[i],window.count{it.values()[i+1]<85},window.size)
        }.filter{it.weakAttempts>=2}.sortedWith(compareByDescending<Recurring>{it.weakAttempts}
            .thenBy{current[labels.indexOf(it.metric)]}).firstOrNull()
    }
}
