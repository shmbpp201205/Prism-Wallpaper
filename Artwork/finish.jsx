#target photoshop
(function(){var dir=File($.fileName).parent.fsName+'/',old=app.displayDialogs;app.displayDialogs=DialogModes.NO;var log=File(dir+'PS.log');log.open('w');try{
 for(var i=0;i<2;i++){
 var name=i?'crescent':'moon',doc=app.open(File(dir+name+'.png'));doc.activeLayer.applyUnSharpMask(86,1.35,4);doc.activeLayer.applyAddNoise(0.85,NoiseDistribution.GAUSSIAN,true);doc.saveAs(File(dir+name+'-PS.png'),new PNGSaveOptions(),true);doc.close(SaveOptions.DONOTSAVECHANGES);
 var key=i?'aod':'lock',ps=app.open(File(dir+key+'.psd'));var l=ps.artLayers.getByName(i?'Lunar rim':'Lunar terrain');ps.activeLayer=l;l.applyUnSharpMask(86,1.35,4);l.applyAddNoise(.85,NoiseDistribution.GAUSSIAN,true);ps.saveAs(File(dir+key+'-PS.psd'),new PhotoshopSaveOptions(),true);ps.close(SaveOptions.DONOTSAVECHANGES);log.writeln(key+' OK');}
 }catch(e){log.writeln(e+' line '+e.line);}finally{log.close();app.displayDialogs=old;}})();
