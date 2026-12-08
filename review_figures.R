ph <- read("phase")
canvas(5,function(){
 for(i in 1:2){
   gap <- c(24,33)[i]
   z <- ph[ph$gap==gap,];z$code <- match(z$optimal,c("S","P","X"))
   heat(z,"tau","gamma","code",c("#4B8890","#E6CDA5","#B57974"),c(.5,1.5,2.5,3.5),
        tr("Carbon price (CNY/t)","碳价（元/吨）"), tr("Channel overlap","渠道重合度"))
   if(i==1) points(123.446,.75,pch=21,bg="white",col="#213B41",cex=1)
   labs<-if(i==1) tr(c("Separating","Pooling"),c("分离","混同")) else
     tr(c("Separating","High type only"),c("分离","仅高效成交"))
   legend("bottomright",labs,fill=c("#4B8890",if(i==1)"#E6CDA5" else "#B57974"),
     bty="o",bg="white",box.col="white",border=NA,cex=.79,inset=.012)
   panel(letters[i],tr(c("Cost gap 24, prior 0.50","Cost gap 33, prior 0.70"),
                       c("成本差 24，先验 0.50","成本差 33，先验 0.70"))[i])
 }
})
canvas(6,function(){
 z<-read("types_price");u<-read("uniform_limit")
 plot(0:150,0:150,type="n",ylim=c(.25,1.45),
      xlab=tr("Carbon price (CNY/t)","碳价（元/吨）"),
      ylab=tr("Willingness to pay for tiering (CNY)","分档愿付上限（元）"))
 for(j in 1:3){s<-z[z$types==c(2,3,5)[j],];lineset(s$tau,s$Kstar,c(navy,green,red)[j],j)}
 lineset(u$tau,u$Kstar,"#53455E",4)
 abline(h=1,col="#aaa",lty=3);points(123.446,1,pch=21,bg="white",cex=.85)
 leg("topright",tr(c("2 types","3 types","5 types","Continuous"),c("2类","3类","5类","连续")),
     c(navy,green,red,"#53455E"),1:4)
 panel("a", tr("Cost distribution and the value of tiering","成本分布与分档价值"))
 d<-read("inverse_cost")
 plot(d$K,d$root,type="n",xlim=c(0,1.12),ylim=c(0,155),
      xlab=tr("Implementation cost K (CNY)","实施成本 K（元）"),
      ylab=tr("Switching carbon price (CNY/t)","切换碳价（元/吨）"))
 rect(0,0,.972621,155,col="#E8F1EF",border=NA)
 abline(v=.972621,col=grey,lty=3)
 with(d[!is.na(d$root),],lineset(K,root,navy))
 text(.44,78,tr("Separating throughout","全程分离"),col=navy,cex=.93)
 points(1,123.446,pch=21,bg="white",col=navy)
 panel("b", tr("Switching price in the binary benchmark","二元基准下的切换碳价"))
})
