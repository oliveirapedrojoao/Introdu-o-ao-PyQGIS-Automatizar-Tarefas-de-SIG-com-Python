projeto = QgsProject.instance()
gestor = projeto.layoutManager()
nome = "Museus por distrito"
antiga = gestor.layoutByName(nome)
if antiga:
    gestor.removeLayout(antiga)

composicao = QgsPrintLayout(projeto)
composicao.initializeDefaults()
composicao.setName(nome)
gestor.addLayout(composicao)

pagina = composicao.pageCollection().page(0)
pagina.setPageSize("A4", QgsLayoutItemPage.Orientation.Portrait)
