*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_FCT7_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@requirements: SSS_FCT8_REQ_074 SSS_FCT8_REQ_037
	...	@author: C. Bernard
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Contrôler les journaux

Vérifier l'affichage de l'IHM 2
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT7_REQ_008
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 3
	Documentation	@requirements: SSS_FCT8_REQ_037
	Lancer le scénario nominal

Contrôler les journaux 4
	Documentation	@requirements: SSS_FCT8_REQ_089
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison

Lancer le scénario nominal 5
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT7_REQ_117
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}
	Lancer le scénario nominal

Provoquer le cas dégradé 6
	Documentation	@requirements: SSS_FCT7_REQ_088 SSS_FCT8_REQ_074
	...	@author: C. Bernard
	...	@writingStatus: validé
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
