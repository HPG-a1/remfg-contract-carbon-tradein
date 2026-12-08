ph <- read("phase")
canvas(5,function(){
 for(i in 1:2){
   gap <- c(24,33)[i]
   z <- ph[ph$gap==gap,];z$code <- match(z$optimal,c("S","P","X"))
   heat(z,"tau","gamma","code",c("#4B8890","#E6CDA5","#B57974"),c(.5,1.5,2.5,3.5),
        "碳价（元/吨）","渠道重合度")
   if(i==1) points(123.446,.75,pch=21,bg="white",col="#213B41",cex=1)
   labs<-if(i==1)c("分离","混同") else c("分离","仅高效成交")
   legend("bottomright",labs,fill=c("#4B8890",if(i==1)"#E6CDA5" else "#B57974"),
     bty="o",bg="white",box.col="white",border=NA,cex=.79,inset=.012)
   panel(letters[i],c("成本差 24，先验 0.50","成本差 33，先验 0.70")[i])
 }
})
canvas(6,function(){
 z<-read("types_price");u<-read("uniform_limit")
 plot(0:150,0:150,type="n",ylim=c(.28,1.23),xlab="碳价（元/吨）",ylab="分档愿付上限（元）")
 for(j in 1:3){s<-z[z$types==c(2,3,5)[j],];lineset(s$tau,s$Kstar,c(navy,green,red)[j],j)}
 lineset(u$tau,u$Kstar,"#53455E",4)
 abline(h=1,col="#aaa",lty=3);points(123.446,1,pch=21,bg="white",cex=.85)
 leg("topright",c("2类","3类","5类","连续"),c(navy,green,red,"#53455E"),1:4)
 panel("a","成本分布与分档价值")
 d<-read("inverse_cost")
 plot(d$K,d$root,type="n",xlim=c(0,1.12),ylim=c(0,155),xlab="实施成本 K（元）",ylab="切换碳价（元/吨）")
 rect(0,0,.972621,155,col="#E8F1EF",border=NA)
 abline(v=.972621,col=grey,lty=3)
 with(d[!is.na(d$root),],lineset(K,root,navy))
 text(.44,78,"全程分离",col=navy,cex=.93)
 points(1,123.446,pch=21,bg="white",col=navy)
 panel("b","二元基准下的切换碳价")
})

