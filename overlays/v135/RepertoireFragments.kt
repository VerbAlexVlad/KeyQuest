package ru.keyquest.core

/** Inclusive 1-based positions in the unfolded performance order. */
data class RepertoireRange(val first:Int,val last:Int){
    init{require(first>=1&&last>=first)}
}
object RepertoireFragments{
    fun count(score:RepertoireScore)=score.notation?.bars?.size?.takeIf{it>0}?:score.onsets.size
    fun byBars(score:RepertoireScore)=score.notation?.bars?.isNotEmpty()==true
    fun label(score:RepertoireScore,index:Int):String{
        val bars=score.notation?.bars.orEmpty()
        return if(bars.isEmpty())"Этап "+index else "Такт "+bars[index-1].number+" (позиция "+index+")"
    }
    fun select(score:RepertoireScore,range:RepertoireRange?):RepertoireScore{
        if(range==null)return score
        require(range.last<=count(score)){"Фрагмент выходит за пределы произведения"}
        val bars=score.notation?.bars.orEmpty()
        val start=if(bars.isNotEmpty())bars[range.first-1].start else score.onsets[range.first-1]
        val end=if(bars.isNotEmpty())bars[range.last-1].end else score.onsets.getOrNull(range.last)?:score.notes.maxOf{it.end}
        val notes=score.notes.filter{it.start>=start&&it.start<end}
        require(notes.isNotEmpty()){"В выбранном фрагменте нет новых нажатий"}
        val carryIn=score.notes.any{it.start<start&&it.end>start}
        val carryOut=notes.any{it.end>end}
        val warnings=score.warnings.toMutableList()
        if(carryIn||carryOut)warnings.add("Фрагмент: ранее начатые удержания не включены, начатые внутри фрагмента ноты сохраняют полную длительность.")
        val notation=score.notation?.let{n->
            n.copy(bars=n.bars.filter{it.start>=start&&it.start<maxOf(end,notes.maxOf{it.end})},
                glyphs=n.glyphs.filter{it.start>=start&&it.start<end},
                sourceWritten=n.sourceWritten&&!carryIn&&!carryOut)
        }
        return score.copy(notes=notes,notation=notation,warnings=warnings)
    }
    fun progressKey(score:RepertoireScore,mode:RepertoireHand,range:RepertoireRange?):String{
        val key=RepertoirePractice.progressKey(score,mode)
        return if(range==null)key else key+"|range:"+(if(byBars(score))"bars" else "onsets")+":"+range.first+":"+range.last
    }
}
