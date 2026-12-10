
    private data class PageRoute(val key:String,val restore:()->Unit,var scroll:Int=0)
    private val navigationTrail=ru.keyquest.core.NavigationTrail<PageRoute>{it.key}
    private var pendingPage:(()->Unit)?=null
    private var pendingReading=false
    private var restoringPage=false
    private var musicTermsEnabled=false
    private var termDialogBuilding=false

    private fun routedPage(restore:()->Unit,reading:Boolean,name:String,title:String,subtitle:String=""){
        pendingPage=restore
        pendingReading=reading
        try{page(name,title,subtitle)}finally{pendingPage=null;pendingReading=false}
    }
    private fun rememberNavigation(name:String,title:String){
        val restore=pendingPage
        musicTermsEnabled=pendingReading
        pendingPage=null;pendingReading=false
        val route=restore?.let{PageRoute(name+"|"+title,it)}
        if(restoringPage){navigationTrail.replace(route);return}
        navigationTrail.current?.let{old->
            old.scroll=runCatching{(body.parent as? android.widget.ScrollView)?.scrollY?:0}.getOrDefault(0)
        }
        navigationTrail.enter(route)
    }
    private fun restorePreviousPage(){
        val previous=navigationTrail.back()?:return
        restoringPage=true
        quiz=null
        try{previous.restore()}finally{restoringPage=false}
        val scroll=runCatching{body.parent as? android.widget.ScrollView}.getOrNull()
        val generation=pageGeneration
        if(scroll!=null){
            val target=previous.scroll
            scroll.viewTreeObserver.addOnGlobalLayoutListener(object:android.view.ViewTreeObserver.OnGlobalLayoutListener{
                override fun onGlobalLayout(){
                    if(scroll.viewTreeObserver.isAlive)scroll.viewTreeObserver.removeOnGlobalLayoutListener(this)
                    if(generation==pageGeneration)scroll.scrollTo(0,target)
                }
            })
            scroll.requestLayout()
        }
    }
    private fun navigationBack():Boolean{
        if(navigationTrail.depth==0)return false
        if(studioCapture!=null){
            android.app.AlertDialog.Builder(this).setTitle("Отменить текущую запись?")
                .setMessage("Несохранённое исполнение будет потеряно.")
                .setNegativeButton("Продолжить запись",null)
                .setPositiveButton("Выйти"){_,_->restorePreviousPage()}.show()
        }else restorePreviousPage()
        return true
    }
    private fun linkMusicTerms(view:TextView,value:String){
        if(!musicTermsEnabled||termDialogBuilding)return
        val generation=pageGeneration
        MusicTermLinks.apply(view,value,gold){term->
            if(generation==pageGeneration&&!isFinishing){
                termDialogBuilding=true
                try{campaignHint(term.title,term.definition,false,true)}
                finally{termDialogBuilding=false}
            }
        }
    }
