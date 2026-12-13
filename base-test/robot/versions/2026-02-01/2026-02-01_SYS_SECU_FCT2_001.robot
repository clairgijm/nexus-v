*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT2_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_FCT2_REQ_085
${exigences_cas_3}	SSS_FCT2_REQ_004
${exigences_cas_4}	SSS_FCT2_REQ_042
${exigences_cas_9}	SSS_FCT2_REQ_015
${base_cas_10}	SSS_FCT2_REQ_121
${exigences_cas_10}	${base_cas_10}
${exigences_cas_11}	SSS_FCT2_REQ_071

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: ${exigences_cas_1}
	Contrôler les journaux
	Provoquer le cas dégradé
	Contrôler les journaux

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_FCT2_REQ_052
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 3
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_3}
	...	@writingStatus: relu
	Couper puis rétablir la liaison

Contrôler les journaux 4
	Documentation	@requirements: ${exigences_cas_4}
	Lancer le scénario nominal	${DELAI}
	Provoquer le cas dégradé
	Couper puis rétablir la liaison	${DELAI}

Contrôler les journaux 5
	Documentation	@requirements: SSS_FCT2_REQ_137
	...	@author: P. Durand
	...	@writingStatus: en cours
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 6
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT2_REQ_090
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé
	Contrôler les journaux
	Contrôler les journaux	${DELAI}

Contrôler les journaux 7
	Documentation	@requirements: SSS_FCT2_REQ_016 SSS_FCT2_REQ_024
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: cas limite
	Contrôler les journaux
	Lancer le scénario nominal
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 8
	Documentation	@requirements: SSS_FCT2_REQ_115
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 9
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_9}
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 10
	Documentation	@requirements: ${exigences_cas_10}
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 11
	Documentation	@requirements: ${exigences_cas_11}
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 12
	Documentation	@requirements: SSS_FCT2_REQ_028
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 13
	Documentation	@requirements: SSS_FCT2_REQ_024 SSS_FCT2_REQ_028 SSS_FCT2_REQ_057
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 14
	Documentation	@requirements: SSS_FCT2_REQ_106
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 15
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT2_REQ_057 SSS_FCT2_REQ_115
	Vérifier l'affichage de l'IHM
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
