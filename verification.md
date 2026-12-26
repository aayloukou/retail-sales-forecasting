---
title: "Prévision des ventes Walmart à 28 jours"
author: "Axel Loukou"
output: html_document
---

## Quatre fenêtres pour choisir, une pour tester

Le script recalcule chaque prévision à partir des ventes disponibles à son origine.


``` r
source("model.R")
```

```
##      model      mae       bias     rmsse
## 1    ARIMA 393.0513 342.524509 1.7065245
## 2 Moyenne4 144.0875   3.121429 0.7008769
## 3    Naif7 159.0405 -17.521429 0.8418643
## 4   SARIMA 142.6576 -34.742984 0.7003496
##         mae        bias       rmsse 
## 143.8199994  -0.1074594   0.6969875
```

``` r
last <- subset(scores,window==5 & selected)
stopifnot(nrow(last)==30,all(table(back$series)==28))
table(last$model)
```

```
## 
## Moyenne4   SARIMA 
##       14       16
```

``` r
sum(last$ae)/sum(last$units)
```

```
## [1] 0.0982871
```

## Comparer les erreurs en volume et en échelle relative


``` r
aggregate(cbind(mae,rmsse,bias)~model,subset(scores,window==5),mean)
```

```
##      model      mae     rmsse       bias
## 1    ARIMA 393.0513 1.7065245 342.524509
## 2 Moyenne4 144.0875 0.7008769   3.121429
## 3    Naif7 159.0405 0.8418643 -17.521429
## 4   SARIMA 142.6576 0.7003496 -34.742984
```

``` r
barplot(sort(setNames(last$rmsse,last$series)),las=2,cex.names=.45,col="#2541b2",ylab="RMSSE")
```

## Exemple de couverture à dix jours


``` r
a <- subset(back,series=="CA_1_FOODS")
z <- subset(future,series=="CA_1_FOODS")
matplot(cbind(a$actual,a$pred),type="l",lty=1,col=c("#0b1640","#008862"),xlab="Jour",ylab="Ventes")
legend("topright",c("Réel","Prévu"),lty=1,col=c("#0b1640","#008862"))
```

``` r
max(0,ceiling(sum(head(z$forecast,10))-5000))
```

```
## [1] 26304
```

Le stock de 5 000 unités est hypothétique. Une commande opérationnelle exige une analyse par référence et des délais réels.
