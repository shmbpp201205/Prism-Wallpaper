#target photoshop
// Assemble genuine, cropped Photoshop layers. Clipping masks are made here
// so the portrait also opens in Photoshop with correctly clipped irises.
var job=$.evalFile(File(JOBFILE));
var oldRuler=app.preferences.rulerUnits, oldDialogs=app.displayDialogs;
var previous=app.documents.length ? app.activeDocument : null;
var output="OK", doc=null, current=null, subject='';
var logfile=File(PROJECT+'/work/ps/'+job.title+'.log');
function log(s,reset){
    logfile.encoding="UTF8";logfile.open(reset?'w':'a');logfile.writeln(s);logfile.close();
}
function compose() {
    var start=new Date().getTime(), activeSet=null, setTitle="";
    app.preferences.rulerUnits=Units.PIXELS;
    app.displayDialogs=DialogModes.NO;
    log(app.name+' '+app.version+' | '+job.title+' | '+job.items.length+" layers | "+new Date(),true);
    doc=app.documents.add(job.width,job.height,72,job.name,NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,BitsPerChannelType.EIGHT,"sRGB IEC61966-2.1");
    var first=doc.activeLayer;
    for (var j=0;j<job.items.length;j++){
        var item=job.items[j];subject=item.id;
        if (item.group!==setTitle) {
            activeSet=doc.layerSets.add();
            activeSet.name=item.group;
            setTitle=item.group;
        }
        current=app.open(File(PROJECT+'/art/painted/'+item.id+'.png'));
        var original=current.activeLayer;
        var x=original.bounds[0].as('px')+item.left;
        var y=original.bounds[1].as('px')+item.top;
        var target=original.duplicate(doc,ElementPlacement.PLACEATBEGINNING);
        current.close(SaveOptions.DONOTSAVECHANGES); current=null;
        app.activeDocument=doc;
        target.name=item.id;
        var dx=x-target.bounds[0].as('px'),dy=y-target.bounds[1].as('px');
        if(dx!==0 || dy!==0)target.translate(dx,dy);
        if (item.opacity!==undefined && item.opacity!==100) target.opacity=item.opacity;
        target.move(activeSet,ElementPlacement.INSIDE);
        doc.activeLayer=target;
        if(item.clipped)target.grouped=true;
        if (!item.visible) target.visible=false;
        log((j+1)+' | '+target.name+' | '+target.bounds[0].as('px')+','+target.bounds[1].as('px')+' | '+((new Date().getTime()-start)/1000).toFixed(1)+'s');
    }
    first.remove();
    var opts = new PhotoshopSaveOptions();
    opts.layers=true;opts.alphaChannels=true;opts.embedColorProfile=true;opts.maximizeCompatibility=true;
    var path=File(PROJECT+'/art/PSD/'+job.title+'.psd');
    doc.saveAs(path,opts,true,Extension.LOWERCASE);
    log('PSD | '+path.fsName);
    doc.flatten();
    doc.resizeImage(UnitValue(job.width/4,'px'),UnitValue(job.height/4,'px'),null,ResampleMethod.BICUBICSHARPER);
    var png=new PNGSaveOptions();png.compression=4;
    doc.saveAs(File(PROJECT+'/work/checks/'+job.title+'_psd.png'),png,true,Extension.LOWERCASE);
    doc.close(SaveOptions.DONOTSAVECHANGES);doc=null;
    output="OK "+job.title+" "+job.items.length+" layers, "+((new Date().getTime()-start)/1000).toFixed(2)+"s";
    log(output);
}
try {compose();}
catch (err) {
    output='FAILED '+subject+' at line '+err.line+' '+err.toString();
    log(output);
    if(current)current.close(SaveOptions.DONOTSAVECHANGES);
    if(doc)doc.close(SaveOptions.DONOTSAVECHANGES);
}finally{
    app.preferences.rulerUnits=oldRuler;
    app.displayDialogs=oldDialogs;
    if(previous)try{app.activeDocument=previous;}catch(_){}
}
output;
