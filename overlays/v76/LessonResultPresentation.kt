package ru.keyquest.app

/** Presentation only: all credits are read from the persisted academy state. */
data class LessonResultPresentation(val total:Int,val correct:Int,val saved:Boolean,
                                    val theoryPassed:Boolean,val complete:Boolean,val xpBefore:Int,val xpAfter:Int){
    init{require(total>0&&correct in 0..total)}
    val percent:Int get()=correct*100/total
    val successfulAttempt:Boolean get()=saved&&correct==total
    val gained:Int get()=if(saved)(xpAfter-xpBefore).coerceAtLeast(0) else 0
    val status:String get()=when{
        !saved->"Результат не сохранён"
        !successfulAttempt->"Нужно повторить материал"
        complete->"Урок полностью освоен"
        theoryPassed->"Теория зачтена · нужна практика"
        else->"Проверь сохранение теории"
    }
}
