*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME1_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: SSS_TOME1_REQ_003 SSS_TOME1_REQ_119 SSS_TOME1_REQ_130 SSS_TOME1_REQ_134
	...	@author: C. Bernard
	...	@writingStatus: en cours
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM
	Contrôler les journaux	${DELAI}

Contrôler les journaux 2
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_110 SSS_TOME1_REQ_030 SSS_TOME1_REQ_056
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_101 SSS_TOME1_REQ_134 SSS_TOME1_REQ_008
	...	@writingStatus: validé
	Provoquer le cas dégradé	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

Couper puis rétablir la liaison 4
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME1_REQ_133 SSS_TOME1_REQ_035 SSS_TOME1_REQ_067 SSS_TOME1_REQ_003 SSS_TOME1_REQ_119 SSS_TOME1_REQ_101
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
