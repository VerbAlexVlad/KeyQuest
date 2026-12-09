package ru.keyquest.app

/** Approximate placement calibrated to the original academy environment, without cropping. */
internal object AcademySceneLayout {
    const val WIDTH=1800
    const val HEIGHT=5400
    data class Point(val x:Float,val y:Float)
    data class Anchor(val lesson:Int,val door:Point,val plaque:Point)
    val anchors: List<Anchor> = listOf(
        Point(.50f,.925f),Point(.74f,.714f),Point(.23f,.614f),Point(.75f,.520f),
        Point(.25f,.444f),Point(.74f,.367f),Point(.25f,.295f),Point(.73f,.220f),
        Point(.25f,.155f),Point(.70f,.083f)
    ).mapIndexed{i,point->Anchor(i+1,point,point)}
    fun scaled(point:Point,width:Float):Point{
        require(width>0f&&width.isFinite())
        require(point.x in 0f..1f&&point.y in 0f..1f)
        return Point(point.x*width,point.y*width*HEIGHT/WIDTH)
    }
}
