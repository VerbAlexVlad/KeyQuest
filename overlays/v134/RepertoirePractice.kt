package ru.keyquest.core

/** Staff selection is a practice aid, not inferred fingering. */
enum class RepertoireHand(val staff:Int?,val label:String){
    BOTH(null,"Обе руки"),RIGHT(1,"Правая"),LEFT(2,"Левая")
}
object RepertoirePractice{
    fun available(score:RepertoireScore):List<RepertoireHand> =
        RepertoireHand.entries.filter{mode->mode.staff==null||score.notes.any{it.staff==mode.staff}}
    fun select(score:RepertoireScore,mode:RepertoireHand):RepertoireScore{
        if(mode==RepertoireHand.BOTH)return score
        val staff=requireNotNull(mode.staff)
        val notes=score.notes.filter{it.staff==staff}
        require(notes.isNotEmpty()){"В выбранном стане нет нот"}
        // Keep absolute times and original note lengths. Prefix rebases to
        // the first selected attack, not each successive attack.
        return score.copy(notes=notes,notation=score.notation?.let{n->
            n.copy(glyphs=n.glyphs.filter{it.staff==staff})
        })
    }
    fun progressKey(score:RepertoireScore,mode:RepertoireHand):String{
        val legacy=score.source+"|"+score.title
        return if(mode==RepertoireHand.BOTH)legacy else legacy+"|hand:"+mode.name
    }
}
