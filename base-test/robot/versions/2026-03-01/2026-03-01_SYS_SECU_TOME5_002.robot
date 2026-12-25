*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME5_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME5_REQ_069
${exigences_cas_5}	SSS_TOME5_REQ_011 SSS_TOME5_REQ_044
${exigences_cas_6}	SSS_TOME5_REQ_021

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: C. Bernard
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_1} SSS_TOME5_REQ_105
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 2
	Documentation	@author: C. Bernard
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	...	@requirements: SSS_TOME5_REQ_061 SSS_TOME5_REQ_071
	Lancer le scénario nominal	${DELAI}
	Provoquer le cas dégradé

Rejouer la séquence opérateur 3
	Documentation	@requirements: SSS_TOME5_REQ_119 SSS_TOME5_REQ_052
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Lancer le scénario nominal
	Provoquer le cas dégradé
	Couper puis rétablir la liaison

Provoquer le cas dégradé 4
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME5_REQ_003 SSS_TOME5_REQ_076 SSS_TOME5_REQ_052
	...	@writingStatus: relu
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 5
	Documentation	@requirements: ${exigences_cas_5}
	...	@author: L. Petit
	...	@writingStatus: en cours
	...	@comment: cas limite
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal
	Couper puis rétablir la liaison

Provoquer le cas dégradé 6
	Documentation	@requirements: ${exigences_cas_6} SSS_TOME5_REQ_061
	...	@author: P. Durand
	...	@writingStatus: en cours
	Couper puis rétablir la liaison

Lancer le scénario nominal 7
	Documentation	@requirements: SSS_TOME5_REQ_138 SSS_TOME5_REQ_128
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

Couper puis rétablir la liaison 8
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME5_REQ_091 SSS_TOME5_REQ_071
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 9
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME5_REQ_128
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison	${DELAI}

Couper puis rétablir la liaison 10
	Documentation	@requirements: SSS_TOME5_REQ_020
	...	@author: C. Bernard
	...	@writingStatus: relu
	Contrôler les journaux
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
