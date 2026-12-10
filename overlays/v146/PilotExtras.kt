package ru.keyquest.core

/** Optional transfer activities. All music is newly authored for KeyQuest.
 * They never replace the required lesson checks or award legacy XP.
 */
object PilotExtras {
    data class Extra(val requiredCursor:Int,val stage:PilotMusic.Stage)
    private fun q(p:Int)=PilotMusic.Tone(p)
    private fun h(p:Int)=PilotMusic.Tone(p,2)
    private fun w(p:Int)=PilotMusic.Tone(p,4)
    private fun echo(title:String,goal:String,explanation:String,instruction:String,vararg pitches:Int)=
        Extra(3,PilotMusic.Stage(title,goal,explanation,instruction,pitches.map{q(it)},"echo"))
    private fun piece(title:String,goal:String,explanation:String,instruction:String,tones:List<PilotMusic.Tone>)=
        Extra(5,PilotMusic.Stage(title,goal,explanation,instruction,tones,"score",true))
    val all=listOf(
        echo("Эхо в горах","Услышать повтор и скачок",
            "Если один звук повторяется, палец остается над той же клавишей. Скачок от до к ми пропускает ре. Сначала напой то, что услышал.",
            "Послушай мотив. Начальная нота до. Повтори все пять звуков, включая повторения.",60,60,64,62,60),
        echo("Короткая загадка","Запоминать фразу с другого начального звука",
            "Мелодия не обязана начинаться с до. Сначала найди начальную высоту, потом следи за движением вверх или вниз. Не пытайся угадать сразу всю фразу.",
            "Первый звук — ре. Послушай шесть звуков и повтори без подписей клавиш.",62,64,62,60,62,64),
        piece("Утренние колокольчики","Различать повторную атаку и долгий звук",
            "У колокольчика каждый удар слышен отдельно. Два одинаковых знака подряд означают два нажатия; одна половинная означает один звук на две доли. Сравни первые два такта.",
            "Сыграй четыре такта правой рукой. Первые два такта заканчиваются длинным звуком.",
            listOf(q(64),q(64),h(62),q(60),q(60),h(62),q(64),q(62),q(64),q(62),w(60))),
        piece("Тихий вечер","Плавно переходить между разными длительностями",
            "В этой мелодии длинные звуки стоят в начале и конце фраз. Считай пульс даже тогда, когда палец остается на клавише. Не ускоряйся на четвертях.",
            "Сначала сыграй по одному такту в медленном темпе, затем соедини их. Попробуй тихую игру, но сила нажатия здесь не оценивается.",
            listOf(h(60),q(62),q(64),h(64),h(62),q(60),q(64),h(62),w(60))),
        piece("Вопрос и ответ","Услышать незавершенную фразу и возвращение к до",
            "Первая половина мелодии заканчивается на ре, словно вопрос. Вторая возвращается к до, словно ответ. Это слуховой опыт, а не правило для любой музыки.",
            "Послушай отдельно начало и конец. Затем сыграй все четыре такта, сохраняя ровный счет.",
            listOf(q(60),q(62),q(64),q(62),h(64),h(62),q(64),q(62),q(60),q(62),w(60)))
    )
    val stages get()=all.map{it.stage}
    fun available(index:Int,cursor:Int)=all.getOrNull(index)?.let{cursor>=it.requiredCursor}==true
}
