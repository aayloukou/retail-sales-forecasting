library(shiny)
f <- read.csv('future.csv')
b <- read.csv('backtest.csv')
ui <- fluidPage(tags$style('body{max-width:1080px;margin:auto;color:#0b1640} h2{color:#2541b2}'),
 h2('Walmart • Ventes et couverture de stock'),
 sidebarLayout(sidebarPanel(selectInput('series','Magasin et catégorie',unique(f$series)),
 sliderInput('lead','Délai de livraison (jours)',1,21,7),sliderInput('extra','Couverture de sécurité (jours)',0,7,3),
 numericInput('stock','Stock disponible et commandes en cours',5000,min=0),
 numericInput('price','Coût hypothétique par unité ($)',2,min=0)),
 mainPanel(h3(textOutput('order')),textOutput('amount'),textOutput('detail'),plotOutput('graph'),
 p('Simulation agrégée par famille sans substitution entre références modélisée. Les coûts sont hypothétiques. La commande par article demande des données de stock plus fines.'))))
server <- function(input,output,session){
 x <- reactive(f[f$series==input$series,])
 units <- reactive({req(input$stock>=0);max(0,ceiling(sum(head(x()$forecast,input$lead+input$extra))-input$stock))})
 output$order <- renderText(paste(units(),'unités à couvrir'))
 output$amount <- renderText({req(input$price>=0);sprintf('Budget simulé : %.2f $',units()*input$price)})
 output$detail <- renderText(paste(x()$model[1],min(x()$date),'au',max(x()$date)))
 output$graph <- renderPlot({
  a <- b[b$series==input$series,]
  plot(1:56,c(a$actual,x()$forecast),type='n',ylim=range(c(a$actual,a$pred,x()$forecast)),xlab='Jour (test puis projection)',ylab='Unités')
  lines(1:28,a$actual,col='#0b1640',lwd=2);lines(1:28,a$pred,col='#2541b2',lwd=2)
  lines(29:56,x()$forecast,col='#008862',lwd=2);abline(v=28.5,lty=2)
  legend('topright',c('Ventes','Test','Projection'),col=c('#0b1640','#2541b2','#008862'),lty=1,bty='n')
 })
}
shinyApp(ui,server)
