*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME2_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME2_REQ_090
${exigences_cas_7}	SSS_TOME2_REQ_116
${exigences_cas_8}	SSS_TOME2_REQ_083
${exigences_cas_9}	SSS_TOME2_REQ_117
${exigences_cas_10}	SSS_TOME2_REQ_102

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: ${exigences_cas_1}
	Provoquer le cas dégradé
	Contrôler les journaux
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME2_REQ_089
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 3
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME2_REQ_049
	Lancer le scénario nominal
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 4
	Documentation	@requirements: SSS_TOME2_REQ_021
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 5
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME2_REQ_039 SSS_TOME2_REQ_090 SSS_TOME2_REQ_021
	Lancer le scénario nominal
	Lancer le scénario nominal

Rejouer la séquence opérateur 6
	Documentation	@requirements: SSS_TOME2_REQ_035
	...	@author: L. Petit
	...	@writingStatus: relu
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 7
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_7}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 8
	Documentation	@requirements: ${exigences_cas_8} SSS_TOME2_REQ_129
	Provoquer le cas dégradé	${DELAI}

Vérifier l'affichage de l'IHM 9
	Documentation	@requirements: ${exigences_cas_9}
	Couper puis rétablir la liaison	${DELAI}

Vérifier l'affichage de l'IHM 10
	Documentation	@author: P. Durand
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: brouillon
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 11
	Documentation	@requirements: SSS_TOME2_REQ_129
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
