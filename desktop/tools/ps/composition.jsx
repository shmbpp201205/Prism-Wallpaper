#target photoshop
// Editable 8192 x 4800 look-development board. Only new, local documents
// created for this job are saved. A pre-existing user document stays open.
var job=$.evalFile(File(JOBFILE));
var oldRuler=app.preferences.rulerUnits, oldDialogs=app.displayDialogs;
var previous=app.documents.length ? app.activeDocument : null;
var output="OK",doc=null,current=null,subject='';
var logfile=File(PROJECT+'/work/ps/'+job.title+'.log');
function log(s,reset){
    logfile.encoding="UTF8";logfile.open(reset?'w':'a');logfile.writeln(s);logfile.close();
}
function namedSet(parent,name) {
    var group=parent.layerSets.add();group.name=name;return group;
}
function compose() {
    var start=new Date().getTime(),activeSet=null,title="",character=null;
    var groups={}, filter=null;
    app.preferences.rulerUnits=Units.PIXELS;
    app.displayDialogs=DialogModes.NO;
    log(app.name+' '+app.version+' | '+job.title+' | '+job.items.length+" layers | "+new Date(),true);
    doc=app.documents.add(job.width,job.height,72,job.name,NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,BitsPerChannelType.EIGHT,"sRGB IEC61966-2.1");
    var first=doc.activeLayer;
    for(var j=0;j<job.items.length;j++){
        var item=job.items[j];subject=item.id;
        if(item.group!==title) {
            title=item.group;
            if(item.character && !character) {
                character=namedSet(doc,'Character · 71');
                character.blendMode=BlendMode.NORMAL;
            }
            if(!item.character && character && !filter){
                doc.activeLayer=character;
                filter=doc.artLayers.add();
                filter.name='Night tint';
                var color=new SolidColor();
                color.rgb.hexValue='24235C';
                doc.selection.selectAll();
                doc.selection.fill(color);
                doc.selection.deselect();
                filter.opacity=23;
                filter.grouped=true;
            }
            activeSet=namedSet(item.character?character:doc,title);
            groups[title]=activeSet;
        }
        current=app.open(File(PROJECT+'/'+item.file));
        var original=current.activeLayer;
        var x=original.bounds[0].as('px')+item.left;
        var y=original.bounds[1].as('px')+item.top;
        var target=original.duplicate(doc,ElementPlacement.PLACEATBEGINNING);
        current.close(SaveOptions.DONOTSAVECHANGES);current=null;
        app.activeDocument=doc;
        target.name=item.id;
        var dx=x-target.bounds[0].as('px'),dy=y-target.bounds[1].as('px');
        if(dx!==0||dy!==0)target.translate(dx,dy);
        if (item.opacity!==undefined&&item.opacity!==100)target.opacity=item.opacity;
        target.move(activeSet,ElementPlacement.INSIDE);
        doc.activeLayer=target;
        if(item.clipped)target.grouped=true;
        if(item.visible===false)target.visible=false;
        log((j+1)+' | '+item.id+' | '+((new Date().getTime()-start)/1000).toFixed(1)+'s');
    }
    first.remove();
    subject="Look development";
    function setLook(night){
        groups['Night · Sky'].visible=night;
        groups['Day · Sky'].visible=!night;
        groups['Night · Light'].visible=night;
        groups['Day · Light'].visible=!night;
        filter.visible=night;
    }
    function capture(suffix){
        var proof=doc.duplicate('Prism proof '+suffix,true);
        proof.flatten();
        proof.resizeImage(UnitValue(2048,'px'),UnitValue(1200,'px'),null,ResampleMethod.BICUBICSHARPER);
        var png=new PNGSaveOptions();png.compression=4;
        proof.saveAs(File(PROJECT+'/work/checks/Prism_Composition_'+suffix+'.png'),png,true,Extension.LOWERCASE);
        proof.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument=doc;
    }
    doc.activeLayer=character;
    setLook(false);
    var dawn='01 · 云光 / Morning',dusk='02 · 星夜 / Starlight';
    doc.layerComps.add(dawn,'Morning sky and warm reflection',false,false,true);
    setLook(true);
    doc.layerComps.add(dusk,'Indigo sky with cool reflected light',false,false,true);
    doc.layerComps.getByName(dawn).apply();
    if(!groups['Day · Sky'].visible || filter.visible)throw Error('day state failed');
    capture('day');
    doc.layerComps.getByName(dusk).apply();
    if(!groups['Night · Light'].visible || !filter.visible)throw Error('night state failed');
    capture('night');
    doc.layerComps.getByName(dawn).apply();
    log("Both layer comps applied");
    var opts=new PhotoshopSaveOptions();
    opts.layers=true;opts.alphaChannels=true;opts.embedColorProfile=true;opts.maximizeCompatibility=true;
    var path=File(PROJECT+'/art/PSD/'+job.title+'.psd');
    doc.saveAs(path,opts,true,Extension.LOWERCASE);
    doc.close(SaveOptions.DONOTSAVECHANGES);doc=null;
    doc=app.open(path);
    if(doc.layerComps.length!==2)throw Error('layer comp count');
    doc.layerComps.getByName(dusk).apply();
    if(!doc.layerSets.getByName('Night · Sky').visible||doc.layerSets.getByName('Day · Sky').visible)throw Error('night round trip');
    doc.layerComps.getByName(dawn).apply();
    if(!doc.layerSets.getByName('Day · Sky').visible||doc.layerSets.getByName('Night · Sky').visible)throw Error('day round trip');
    log('Reopened '+doc.name+' | both looks verified | '+doc.layers.length+' root layers');
    doc.close(SaveOptions.DONOTSAVECHANGES);doc=null;
    output="OK "+job.title+" "+(job.items.length+1)+" layers, "+((new Date().getTime()-start)/1000).toFixed(2)+"s";
    log(output);
}
try{compose();}
catch(err) {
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
