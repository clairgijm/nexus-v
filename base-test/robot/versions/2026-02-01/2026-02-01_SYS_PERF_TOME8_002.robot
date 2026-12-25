*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME8_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_4}	SSS_TOME8_REQ_049
${base_cas_7}	SSS_TOME8_REQ_024
${exigences_cas_7}	${base_cas_7}, SSS_TOME8_REQ_111
${base_cas_8}	SSS_TOME8_REQ_044
${exigences_cas_8}	${base_cas_8}
${exigences_cas_10}	SSS_TOME8_REQ_019

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@requirements: SSS_TOME8_REQ_118
	...	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM

Contrôler les journaux 2
	Documentation	@requirements: SSS_TOME8_REQ_050
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}
	Contrôler les journaux

Couper puis rétablir la liaison 3
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	...	@requirements: SSS_TOME8_REQ_011
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_4}
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 5
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: SSS_TOME8_REQ_056
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 6
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME8_REQ_117
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_7}
	Vérifier l'affichage de l'IHM	${DELAI}

Vérifier l'affichage de l'IHM 8
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_8} SSS_TOME8_REQ_117
	...	@writingStatus: en cours
	Lancer le scénario nominal	${DELAI}

Couper puis rétablir la liaison 9
	Documentation	@requirements: SSS_TOME8_REQ_015 SSS_TOME8_REQ_050 SSS_TOME8_REQ_049
	...	@author: M. Moreau
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux

Rejouer la séquence opérateur 10
	Documentation	@requirements: ${exigences_cas_10}
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM

Contrôler les journaux 11
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME8_REQ_111
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	Contrôler les journaux

Provoquer le cas dégradé 12
	Documentation	@requirements: SSS_TOME8_REQ_127
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Contrôler les journaux	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
