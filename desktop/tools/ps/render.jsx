#target photoshop
// All of the artwork is painted in empty RGB documents. This script receives
// Bezier points, brushes, palettes and layer names. It never opens an image.
var job = $.evalFile(new File(JOBFILE));
var oldRuler = app.preferences.rulerUnits, oldDialogs=app.displayDialogs;
var oldDoc = app.documents.length ? app.activeDocument : null;
var output = 'OK', currentDoc=null, foreground=null, strokeNo=0, layerName="";
var c = charIDToTypeID, s = stringIDToTypeID;
var logFile = File(PROJECT + '/work/ps/' + job.title + '.log');
function logLine(str,reset){
    logFile.encoding = "UTF8";
    logFile.open(reset?"w":"a"); logFile.writeln(str); logFile.close();
}
function swatch(hex) {
    var sc=new SolidColor(); sc.rgb.hexValue=hex;
    return sc;
}
function rgbDesc(hex) {
    var d = new ActionDescriptor();
    d.putDouble(c('Rd  '),parseInt(hex.substr(0,2),16));
    d.putDouble(c('Grn '),parseInt(hex.substr(2,2),16));
    d.putDouble(c('Bl  '),parseInt(hex.substr(4,2),16));
    return d;
}
function gradient(g,opacity) {
    var d = new ActionDescriptor();
    var from = new ActionDescriptor();
    from.putUnitDouble(c('Hrzn'),c('#Pxl'),g[1]);
    from.putUnitDouble(c('Vrtc'),c('#Pxl'),g[2]);
    d.putObject(c('From'),c('Pnt '),from);
    var to = new ActionDescriptor();
    to.putUnitDouble(c('Hrzn'),c('#Pxl'),g[3]);
    to.putUnitDouble(c('Vrtc'),c('#Pxl'),g[4]);
    d.putObject(c('T   '),c('Pnt '),to);
    d.putEnumerated(c('Type'),c('GrdT'),c(g[0]==="rad"?'Rdl ':'Lnr '));
    d.putBoolean(c('Dthr'),true);
    d.putBoolean(c('UsMs'),true);
    d.putUnitDouble(c("Opct"), c("#Prc"), opacity);
    d.putEnumerated(c('Md  '),c('BlnM'),c('Nrml'));
    var gr = new ActionDescriptor();
    gr.putString(c('Nm  '),'Prism / silk');
    gr.putEnumerated(c('GrdF'),c('GrdF'),c('CstS'));
    gr.putDouble(c('Intr'),4096);
    var cols = new ActionList(), alphas = new ActionList();
    for (var i=0;i<g[5].length;i++){
        var stop=g[5][i], pos=Math.round(4096*stop[0]);
        var item = new ActionDescriptor();
        item.putObject(c('Clr '),c('RGBC'),rgbDesc(stop[1]));
        item.putEnumerated(c('Type'),c('Clry'),c('UsrS'));
        item.putInteger(c('Lctn'),pos);
        item.putInteger(c('Mdpn'),50);
        cols.putObject(c('Clrt'),item);
        var op = new ActionDescriptor();
        op.putUnitDouble(c('Opct'),c('#Prc'),stop[2]*100);
        op.putInteger(c('Lctn'),pos);
        op.putInteger(c('Mdpn'),50);
        alphas.putObject(c('TrnS'),op);
    }
    gr.putList(c('Clrs'),cols); gr.putList(c('Trns'),alphas);
    d.putObject(c('Grad'),c('Grdn'),gr);
    d.putEnumerated(s('gradientInterpolationMethod'),s('gradientInterpolationMethodType'),s('classic'));
    executeAction(c('Grdn'),d,DialogModes.NO);
}
function shapePath(doc, shapes) {
    var subs=[];
    for (var a=0;a<shapes.length;a++){
        var src=shapes[a];
        if(src.length<2)continue;
        var p=new SubPathInfo();
        p.closed=true;
        p.operation=ShapeOperation.SHAPEADD;
        var points=[];
        for (var i=0;i<src.length;i++){
            var raw=src[i], point=new PathPointInfo();
            point.kind=PointKind.CORNERPOINT;
            point.anchor=[raw[0],raw[1]];
            point.leftDirection=raw.length>4 ? [raw[4],raw[5]]:[raw[0],raw[1]];
            point.rightDirection=raw.length>2 ? [raw[2],raw[3]]:[raw[0],raw[1]];
            points.push(point);
        }
        p.entireSubPath=points; subs.push(p);
    }
    return doc.pathItems.add('Silk pen',subs);
}
function paintLayer() {
    var doc=currentDoc, l=doc.activeLayer;
    var locked=false;
    for (strokeNo=0;strokeNo<foreground.ops.length;strokeNo++){
        var op=foreground.ops[strokeNo];
        if (op[0]==="lock"){
            locked=op[1];
            l.transparentPixelsLocked=locked;
            continue;
        }
        if (op[0]==="grain"){
            l.applyAddNoise(op[1],NoiseDistribution.GAUSSIAN,true);
            continue;
        }
        var path=shapePath(doc,op[1]);
        path.makeSelection(op[4],true,SelectionType.REPLACE);
        path.remove();
        if (op[0]==="erase") doc.selection.clear();
        else if(typeof op[2]==="string"){
            doc.selection.fill(swatch(op[2]),ColorBlendMode.NORMAL,op[3]*100,locked);
        }else gradient(op[2],op[3]*100);
        doc.selection.deselect();
    }
    if(locked)l.transparentPixelsLocked=false;
}
function runJob() {
    var start=new Date().getTime();
    logLine(app.name+" "+app.version+" | "+job.title+" | "+job.items.length+" layers | "+new Date(),true);
    app.preferences.rulerUnits=Units.PIXELS;
    app.displayDialogs=DialogModes.NO;
    for (var j=0;j<job.items.length;j++) {
        foreground=job.items[j];
        layerName=foreground.id;
        currentDoc=app.documents.add(foreground.w,foreground.h,72,layerName,NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,BitsPerChannelType.EIGHT,"sRGB IEC61966-2.1");
        currentDoc.activeLayer.name=layerName;
        currentDoc.suspendHistory("Prism • "+layerName,"paintLayer()");
        var save = new PNGSaveOptions();
        save.compression=3; save.interlaced=false;
        currentDoc.saveAs(File(PROJECT+'/art/painted/'+layerName+'.png'), save, true, Extension.LOWERCASE);
        currentDoc.close(SaveOptions.DONOTSAVECHANGES);
        currentDoc=null;
        logLine((j+1)+" | "+layerName+" | "+foreground.ops.length+" | "+((new Date().getTime()-start)/1000).toFixed(2)+"s");
    }
    output="OK "+job.items.length+" layers, "+((new Date().getTime()-start)/1000).toFixed(2)+"s";
    logLine(output);
}
try { runJob(); }
catch(err) {
    output="FAILED "+layerName+" brush "+strokeNo+" line "+err.line+" "+err.toString();
    logLine(output);
    if (currentDoc)currentDoc.close(SaveOptions.DONOTSAVECHANGES);
}finally{
    app.preferences.rulerUnits=oldRuler;
    app.displayDialogs=oldDialogs;
    if (oldDoc) try{app.activeDocument=oldDoc;}catch(_) {}
}
output;
