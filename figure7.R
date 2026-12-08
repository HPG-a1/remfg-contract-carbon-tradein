canvas(7,function(){
 z<-read("distortion_regions")
 z$code<-match(z$region,c("cap","distortion","exit","equal_coverage"))
 cols<-c("#E7CD9F","#6DA9A4","#9C6975","#394D69")
 heat(z,"gamma","gap","code",cols,seq(.5,4.5,1),
      tr("Channel overlap","渠道重叠度"), tr("Efficiency cost gap (CNY/unit)","效率成本差（元/件）"))
 points(.75,24,pch=21,bg="white",cex=.85)
 # Delta=0 equality can occupy a single grid row: draw it explicitly.
 eq<-z[z$region=="equal_coverage",]
 points(eq$gamma,eq$gap,pch=15,cex=.47,col=cols[4],xpd=NA)
 legend("center",legend=tr(c("Cap binding","Order distortion","Low type exits","Equal coverage, cap slack"),
                           c("上限绑定","正订单扭曲","低效型退出","覆盖相同、上限松弛")),
        fill=cols,border=NA,bty="o",box.col="white",bg="white",cex=.68)
 panel("a", tr("Low-type order under a common rebate","共同回扣下的低效率订单"))
 s<-read("source_domain_range")
 heat(s,"d1_over_d2","betaH","in_domain",c("#E1DAD0","#7B9BAF"),c(-.5,.5,1.5),
      tr("Ratio of high- to low-grade demand","优质与普通等级需求之比"),
      tr("High-grade share of the high type","高效率型的优质占比"))
 r<-seq(.5,2,length.out=250);lines(r,r/(1+r),lty=2,lwd=1.5,col="#354757")
 text(1.1,.80,tr("Outside: not enough high-grade demand","域外：优质品销量不足"),cex=.79,col="#453E39")
 text(1.50,.405,tr("Inside: closed form holds","域内：原式吻合"),cex=.79,col="#183542")
 panel("b", tr("Where the literature benchmark applies","文献基准的适用范围"))
})
