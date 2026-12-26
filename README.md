# Retail Sales Forecasting • Walmart M5

[Comparateur interactif](https://aayloukou.github.io/retail-sales-forecasting/#comparison) · [English summary](https://aayloukou.github.io/retail-sales-forecasting/en.html) · [Calculs exécutés](verification.md)

### Erreur par magasin et catégorie

WAPE sur les 28 jours du test. La somme des erreurs absolues est divisée par les ventes réelles. Un écart négatif indique un gain. Examiner les séries où la référence reste meilleure avant de déployer le modèle. Vérifier les ruptures et délais par article.

Lancer `python3 render.py` depuis la racine pour régénérer les deux pages à partir des résultats enregistrés. Le module `comparison.py` contrôle les agrégats et calcule les écarts avant publication. Le bouton Imprimer / PDF utilise le navigateur.

[Rapport et simulateur en ligne](https://aayloukou.github.io/retail-sales-forecasting/) · [Étude R Markdown](etude.Rmd) · [Application Shiny](app.R)

Comment prévoir quatre semaines de ventes par magasin et catégorie ? Les 30 séries couvrent 10 magasins et 3 familles. Les quantités historiques sont agrégées depuis 30 490 couples article-magasin.

## Résultats

Sur les 28 jours se terminant le 19 juin 2016, SARIMA obtient la plus faible MAE (142,66 unités). La sélection par série sur les quatre fenêtres précédentes donne 16 SARIMA et 14 moyennes saisonnières. Elle obtient un RMSSE moyen de 0,697 et un WAPE de 9,83 %. Le modèle ARIMA non saisonnier a été simplifié de (1,1,1) à (1,1,0) après des avertissements d’inversibilité au premier calcul. Le test a donc été consulté pendant le diagnostic. Les écarts ne constituent pas une garantie de performance future.

## Reproduction

Depuis la racine du dépôt, installer les dépendances dans R puis lancer le tableau de bord.

    install.packages(c("shiny","knitr","jsonlite"))
    shiny::runApp(".")

Recalculer les modèles et les graphiques depuis les données agrégées avec R et Python 3.10+.

    Rscript model.R
    Rscript test.R
    python3 render.py

Le fichier scores.csv contient les 600 évaluations. backtest.csv contient le test final, future.csv la projection historique à horizon 28 jours après réajustement. Le tableau de bord calcule un besoin agrégé à partir d’hypothèses, sans optimiser les commandes par référence.

Pour refaire l’extraction facultative, installer pandas 2.3.3 et numpy 2.2.6 sous Python 3.12 puis exécuter python extract.py. Vérifier l’empreinte dans data/audit.json et relire les conclusions avant toute actualisation. Les données brutes ne sont pas incluses.

Sources • [Walmart M5 Forecasting Accuracy](https://www.kaggle.com/competitions/m5-forecasting-accuracy) via [Nixtla](https://github.com/Nixtla/m5-forecasts). Calculs et agrégations pédagogiques • Axel Loukou.
