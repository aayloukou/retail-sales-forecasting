library(jsonlite)
d <- do.call(rbind,lapply(list.files("data",pattern="[.]csv$",full.names=TRUE),read.csv))
dates <- as.Date(d[[1]])
y <- as.matrix(d[,-1])
N <- nrow(y)
stopifnot(all(diff(dates)==1),ncol(y)==30,all(is.finite(y)),all(y>=0))
models <- c("Naif7","ARIMA","SARIMA","Moyenne4")
predict28 <- function(x) {
 z <- ts(tail(x,364),frequency=7)
 # Fix model orders before validation. Nonnegative forecasts.
 fit <- function(seas){
   m <- if(seas) arima(z,order=c(1,0,0),seasonal=list(order=c(0,1,1),period=7),method="CSS",optim.control=list(maxit=300)) else arima(z,order=c(1,1,0),method="CSS",optim.control=list(maxit=300))
   stopifnot(m$code==0)
   pmax(0,as.numeric(predict(m,n.ahead=28)$pred))
 }
 cbind(Naif7=rep(tail(x,7),4),ARIMA=fit(FALSE),SARIMA=fit(TRUE),Moyenne4=rep(rowMeans(matrix(tail(x,28),7)),4))
}
one <- function(k) {
 x <- y[,k]
 scores <- list()
 for(j in 1:5){
   i <- N-28*(6-j)
   pre <- x[1:i]
   actual <- x[i+(1:28)]
   pred <- predict28(pre)
   e <- pred-actual
   scale <- mean(diff(pre[which(pre>0)[1]:i])^2)
   scores[[j]] <- data.frame(series=colnames(y)[k],window=j,start=dates[i+1],model=models,
      mae=colMeans(abs(e)),bias=colMeans(e),rmsse=sqrt(colMeans(e^2)/scale),ae=colSums(abs(e)),units=sum(actual))
 }
 q <- do.call(rbind,scores)
 validation <- subset(q,window<5)
 means <- tapply(validation$rmsse,validation$model,mean)
 chosen <- names(which.min(means))
 q$selected <- q$model==chosen
 path <- data.frame(series=colnames(y)[k],date=tail(dates,28),actual=actual,pred=pred[,chosen],baseline=pred[,1],model=chosen)
 future <- data.frame(series=colnames(y)[k],date=dates[N]+1:28,forecast=predict28(x)[,chosen],model=chosen)
 list(q,path,future)
}
res <- lapply(1:ncol(y),one)
allrows <- function(i) do.call(rbind,lapply(res,'[[',i))
scores <- allrows(1); back <- allrows(2); future <- allrows(3)
stopifnot(nrow(scores)==600,nrow(back)==840,nrow(future)==840,all(is.finite(scores$rmsse)),all(future$forecast>=0))
write.csv(scores,'scores.csv',row.names=FALSE)
write.csv(back,'backtest.csv',row.names=FALSE)
write.csv(future,'future.csv',row.names=FALSE)
print(aggregate(cbind(mae,bias,rmsse)~model,subset(scores,window==5),mean))
print(colMeans(subset(scores,window==5 & selected,select=c(mae,bias,rmsse))))
