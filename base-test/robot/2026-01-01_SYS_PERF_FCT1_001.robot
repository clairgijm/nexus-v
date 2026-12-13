*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_FCT1_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_FCT1_REQ_057
${exigences_cas_5}	SSS_FCT1_REQ_055
${base_cas_8}	SSS_FCT1_REQ_042
${exigences_cas_8}	${base_cas_8}
${base_cas_9}	SSS_FCT1_REQ_099
${exigences_cas_9}	${base_cas_9}

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: ${exigences_cas_1}
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison

Lancer le scénario nominal 2
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT1_REQ_035
	...	@writingStatus: en cours
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
	Documentation	@requirements: SSS_FCT1_REQ_089
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 4
	Documentation	@requirements: SSS_FCT1_REQ_012
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Provoquer le cas dégradé 5
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_5}
	...	@writingStatus: relu
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 6
	Documentation	@requirements: SSS_FCT1_REQ_105
	...	@author: P. Durand
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 7
	Documentation	@requirements: SSS_FCT1_REQ_036
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Contrôler les journaux 9
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_9}
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	Vérifier l'affichage de l'IHM	${DELAI}
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 10
	Documentation	@requirements: SSS_FCT1_REQ_045 SSS_FCT1_REQ_057 SSS_FCT1_REQ_036
	Provoquer le cas dégradé

Lancer le scénario nominal 11
	Documentation	@requirements: SSS_FCT1_REQ_025 SSS_FCT1_REQ_035
	Couper puis rétablir la liaison	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
