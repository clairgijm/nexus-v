*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME1_005.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME1_REQ_116 SSS_TOME1_REQ_064
${exigences_cas_5}	SSS_TOME1_REQ_104
${exigences_cas_6}	SSS_TOME1_REQ_009 SSS_TOME1_REQ_042
${exigences_cas_7}	SSS_TOME1_REQ_139

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@requirements: ${exigences_cas_1} SSS_TOME1_REQ_018
	...	@author: J. Martin
	...	@writingStatus: validé
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME1_REQ_125 SSS_TOME1_REQ_130 SSS_TOME1_REQ_104
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 3
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_070 SSS_TOME1_REQ_018 SSS_TOME1_REQ_075
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

Vérifier l'affichage de l'IHM 4
	Documentation	@requirements: SSS_TOME1_REQ_075 SSS_TOME1_REQ_119
	Rejouer la séquence opérateur	${DELAI}
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: ${exigences_cas_5} SSS_TOME1_REQ_015
	Provoquer le cas dégradé

Lancer le scénario nominal 6
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	...	@requirements: ${exigences_cas_6}
	Couper puis rétablir la liaison
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 7
	Documentation	@author: P. Durand
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_7} SSS_TOME1_REQ_043 SSS_TOME1_REQ_130
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
