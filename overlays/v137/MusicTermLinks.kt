package ru.keyquest.app

import android.text.SpannableString
import android.text.Spanned
import android.text.TextPaint
import android.text.method.LinkMovementMethod
import android.text.style.ClickableSpan
import android.view.View
import android.widget.TextView
import ru.keyquest.core.MusicTerms

internal object MusicTermLinks{
    fun apply(view:TextView,value:String,gold:Int,open:(MusicTerms.Term)->Unit){
        val matches=MusicTerms.matches(value)
        if(matches.isEmpty())return
        val text=SpannableString(value)
        for(m in matches){
            text.setSpan(object:ClickableSpan(){
                override fun onClick(widget:View)=open(m.term)
                override fun updateDrawState(ds:TextPaint){
                    ds.color=gold
                    ds.isUnderlineText=true
                }
            },m.start,m.end,Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        view.text=text
        view.movementMethod=LinkMovementMethod.getInstance()
        view.highlightColor=0x44e5c27b
    }
}
