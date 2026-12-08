package ru.keyquest.app

import android.graphics.Color
import android.graphics.drawable.GradientDrawable

/** Local palette only; no progression or persisted state is changed. */
object WorldAtmosphere {
    data class Theme(val name:String,val subtitle:String,val top:Int,val bottom:Int,val accent:Int){
        fun backdrop(radius:Float)=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(top,bottom)).apply{
            cornerRadius=radius
            setStroke(2,accent)
        }
    }
    private fun theme(name:String,subtitle:String,top:String,bottom:String,accent:String)=
        Theme(name,subtitle,Color.parseColor(top),Color.parseColor(bottom),Color.parseColor(accent))
    private val themes=listOf(
        theme("Врата академии","Начало музыкального путешествия","#253B36","#14252C","#E6C681"),
        theme("Библиотека нот","Знаки, линии и музыкальные символы","#3C3152","#20223E","#D7B5F1"),
        theme("Долина ритма","Пульс, движение и время","#573927","#292B39","#F0B87A"),
        theme("Мосты двух рук","Встреча двух музыкальных голосов","#23505C","#192E46","#9BDDD9"),
        theme("Сад гамм","Ступени и интервалы","#2B4C37","#1C2934","#C2DFA0"),
        theme("Чертог гармонии","Созвучия и их разрешения","#503D5C","#25243D","#E1B9DD"),
        theme("Озеро эха","Слушай и узнавай","#20445B","#1C2A42","#A6D8FA"),
        theme("Башня выразительности","Характер, динамика и фразы","#57313E","#312333","#F1BBC0"),
        theme("Мастерская инструментов","Освой возможности Casio","#344754","#202D3B","#B5DAE7"),
        theme("Путь нотных свитков","Читай и играй без подсказок","#514332","#302C37","#F2D5A1"),
        theme("Мастерская мелодий","Создавай собственную музыку","#43335E","#282642","#D9B9F5"),
        theme("Большой концертный зал","Подготовь своё исполнение","#62452E","#312B40","#F6D991")
    )
    fun forWorld(number:Int)=themes[number-1]
}
