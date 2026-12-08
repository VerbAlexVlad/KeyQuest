package ru.keyquest.app

/** Diagnostic rows are display data, not separate pass criteria. */
object PracticeReport {
    data class Metric(val name:String,val score:Int,val advice:String){
        init{require(score in 0..100)}
    }
    fun expression(pitch:Int,rhythm:Int,hold:Int,expressive:Int,pedal:Int)=listOf(
        Metric("Точность нот",pitch,"Сверь клавиши и октавы с нотным примером."),
        Metric("Ритм",rhythm,"Сыграй медленнее под ровный метроном."),
        Metric("Удержание клавиш",hold,"Сравни момент отпускания клавиш с длительностями."),
        Metric("Выразительность",expressive,"Повтори упражнение на динамику или связность."),
        Metric("Педаль",pedal,"Проверь, когда нужно нажать и отпустить педаль.")
    )
    fun priorities(metrics:List<Metric>)=metrics.filter{it.score<85}.sortedBy{it.score}
    fun party(right:Boolean,left:Boolean)=when{
        right&&left->"Обе партии"
        right->"Правая партия"
        left->"Левая партия"
        else->"Партия не указана"
    }
}
