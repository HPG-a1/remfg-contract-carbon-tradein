# Run from the directory containing model.py and experiment.py.
#
# Figure language: "en" (default, for the English manuscript) or "zh" (the Chinese
# draft). Every label goes through tr(), so the same code draws both versions:
#     AOR_FIG_LANG=zh Rscript render.R all
fig_lang <- tolower(Sys.getenv("AOR_FIG_LANG", "en"))
tr <- function(en, zh) if (fig_lang == "zh") zh else en
out <- "output"
read <- function(n) read.csv(file.path(out, paste0(n, ".csv")), fileEncoding="UTF-8-BOM")
font <- Sys.getenv("AOR_PLOT_FONT",
  if (fig_lang == "zh") if (.Platform$OS.type == "windows") "Microsoft YaHei" else "Noto Sans CJK SC" else "sans")
navy <- "#22576D"; red <- "#BB6346"; green <- "#419381"; grey <- "#616E74"
canvas <- function(id, draw) {
  choice <- Sys.getenv("AOR_FIGURE","all")
  if(choice != "all" && choice != as.character(id)) return(invisible(NULL))
  for (ext in c("pdf","png")) {
    path <- file.path(out,paste0("fig",id,".",ext))
    if(ext=="pdf") cairo_pdf(path,width=8.2,height=3.4,family=font,bg="white")
    else png(path,width=8.2,height=3.4,units="in",res=360,type="cairo",family=font,bg="white")
    par(mfrow=c(1,2),mar=c(3.9,4.15,2.75,1.25),mgp=c(2.5,.65,0),tcl=-.25,
        bty="l",las=1,cex.axis=.84,cex.lab=.95,col.axis=grey,col.lab="#26363B",
        col="#26363B",fg=grey,xaxs="i",yaxs="i",family=font)
    draw(); dev.off()
  }
}
panel <- function(letter,title) {
  mtext(letter,3,at=par("usr")[1],line=1.2,adj=0,font=2,cex=1.04)
  mtext(title,3,line=1.2,adj=.60,cex=.92)
}
leg <- function(where,labels,cols,lty=rep(1,length(labels))) {
 legend(where,labels,col=cols,lty=lty,lwd=2,bty="n",cex=.76,seg.len=1.45,inset=.015)
}
lineset <- function(x,y,col,lty=1) lines(x,y,col=col,lwd=2,lty=lty)
a <- read("ablation")
canvas(1,function() {
  # Two-line labels: single-line English labels would be suppressed as overlapping tick marks.
  labels <- tr(c("Both\noff","Carbon\nprice only","Trade-in\nonly","Both\nchannels"),
               c("均关闭","仅碳价","仅换新","两者并存"))
  z <- a[c(1,3,2,4),]
  x <- barplot(rbind(z$full_qL,z$menu_qL),beside=TRUE,space=c(.06,.9),cex.names=.8,
    col=c(navy,green),border=NA,names.arg=labels,ylim=c(0,.8),
    ylab=tr("Low-type order quantity","低效率型订购量"))
  legend("topright",tr(c("Complete information","Private information"),
                       c("完全信息","私有信息")),fill=c(navy,green),border=NA,bty="n",horiz=TRUE,cex=.72)
  panel("a", tr("When orders start to diverge","订购量何时开始偏离"))
  barplot(rbind(z$menu_erent,z$alloc),beside=FALSE,space=.8,col=c(navy,red),border=NA,
    names.arg=labels,cex.names=.8,ylim=c(0,9.5),ylab=tr("OEM profit loss (CNY)","OEM 利润损失（元）"))
  legend("top",tr(c("Expected rent","Allocative loss"),c("期望信息租金","配置损失")),
       fill=c(navy,red),border=NA,bty="n",horiz=TRUE,cex=.72)
  panel("b", tr("Composition of the profit loss","利润损失的构成"))
})
p <- read("price"); threshold <- read("threshold")$price
canvas(2,function() {
  plot(p$price,p$gain,type="n",ylim=c(.93,1.1),
       xlab=tr("Carbon price (CNY/t)","碳价（元/吨）"),
       ylab=tr("Menu gross benefit G (CNY)","菜单毛收益 G（元）"))
  abline(h=1,col=red,lty=2); abline(v=threshold,col="#B0B5B7",lty=3)
  lineset(p$price,p$gain,navy); points(threshold,1,pch=21,bg="white",col=red,cex=1.1)
  text(threshold, .952, sprintf("%.2f",threshold),cex=.75,col=red)
  leg("topright",tr(c("Gross benefit","Execution cost, 1 CNY"),c("毛收益","执行成本 1 元")),
      c(navy,red),c(1,2));panel("a", tr("Execution cost and the switching point","实施成本与切换点"))
  plot(p$price,p$menu_rentH,type="n",ylim=c(10.2,14.3),
       xlab=tr("Carbon price (CNY/t)","碳价（元/吨）"),
       ylab=tr("High-type rent (CNY)","高效率型信息租金（元）"))
  lineset(p$price,p$menu_rentH,navy);lineset(p$price,p$pool_rentH,red,2)
  leg("right",tr(c("Separating menu","Uniform contract"),c("分离菜单","统一合同")),c(navy,red),c(1,2))
  panel("b", tr("Rent under the two contracts","两种合同下的租金"))
})
f <- read("rebate")
canvas(3,function() {
  for (i in 1:2) {
    fld <- c("loss","alloc")[i]; ylim <- c(0,max(f[[fld]])*1.20)
    plot(0:80,rep(0,81),type="n",ylim=ylim,
         xlab=tr("Type cost gap \u0394 (CNY/unit)","类型成本差 \u0394（元/件）"),
         ylab=tr(c("OEM profit loss (CNY)","Joint allocative loss (CNY)"),
                c("OEM 利润损失（元）","供需双方配置损失（元）"))[i])
    for (j in 1:3) {
      sub <- f[f$rebate==c(0,100,200)[j],]
      lineset(sub$gap,sub[[fld]],c(navy,red,green)[j],j)
    }
    legend("topleft",tr(c("0 CNY","100 CNY","200 CNY"),c("0 元","100 元","200 元")),
         col=c(navy,red,green),lty=1:3,lwd=2,bty="n",cex=.72,horiz=TRUE)
    panel(letters[i],tr(c("Profit loss at a fixed rebate","Allocative loss net of rent"),
                        c("回扣固定时的利润损失","剔除租金后的配置损失"))[i])
  }
})
heat <- function(data,x,y,z,cols,breaks,xlab,ylab) {
  xs<-sort(unique(data[[x]]));ys<-sort(unique(data[[y]]))
  grid<-matrix(NA_real_,length(xs),length(ys))
  grid[cbind(match(data[[x]],xs),match(data[[y]],ys))]<-data[[z]]
  image(xs,ys,grid,breaks=breaks,col=cols,xlab=xlab,ylab=ylab,useRaster=TRUE)
  list(x=xs,y=ys,z=grid)
}
canvas(4,function(){
  d<-read("overlap"); s<-read("slope"); mx<-max(d$wedge)
  h<-heat(d,"price","overlap","wedge",colorRampPalette(c("#F5F7F3","#AAD1C8","#497F86","#183D56"))(80),
    seq(-1e-8,mx+1e-8,length.out=81),
    tr("Carbon price (CNY/t)","碳价（元/吨）"), tr("Channel overlap","渠道重合度"))
  contour(h$x,h$y,h$z,levels=c(.02,.06,.10),add=TRUE,col="#34434D",labcex=.85)
  panel("a", tr("Low-type order wedge (units)","低效率型订购量差（件）"))
  # Discrete sign classes protect zero regions from floating-point colour noise.
  s$sign<-ifelse(abs(s$change)<1e-8,0,sign(s$change))
  heat(s,"gap","prior","sign",c("#77A9BA","#F5F4ED","#D7987E"),c(-1.5,-.5,.5,1.5),
       tr("Type cost gap \u0394 (CNY/unit)","类型成本差 \u0394（元/件）"),
       tr("Prior of the high type","高效率型概率"))
  legend("topleft",tr(c("Narrower","Unchanged","Wider"),c("缩小","持平","扩大")),
         fill=c("#77A9BA","#F5F4ED","#D7987E"),border=NA,bty="o",box.col="white",bg="white",
         horiz=TRUE,cex=.62,inset=.01)
  panel("b", tr("Carbon price 50 vs 150 CNY/t","碳价由 50 升至 150 的影响"))
})
