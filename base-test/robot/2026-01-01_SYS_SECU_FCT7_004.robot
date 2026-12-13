*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT7_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_FCT7_REQ_076, SSS_FCT7_REQ_108
${exigences_cas_2}	SSS_FCT7_REQ_017
${exigences_cas_5}	SSS_FCT7_REQ_139
${exigences_cas_7}	SSS_FCT7_REQ_074
${exigences_cas_8}	SSS_FCT7_REQ_034
${exigences_cas_9}	SSS_FCT7_REQ_011
${exigences_cas_10}	SSS_FCT7_REQ_053
${exigences_cas_11}	SSS_FCT7_REQ_108
${exigences_cas_12}	SSS_FCT7_REQ_112
${exigences_cas_13}	SSS_FCT7_REQ_070
${exigences_cas_15}	SSS_FCT7_REQ_016

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_1} SSS_FCT7_REQ_040
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Couper puis rétablir la liaison 2
	Documentation	@requirements: ${exigences_cas_2}
	...	@author: J. Martin
	...	@writingStatus: brouillon
	...	@comment: à rejouer après chaque livraison
	Couper puis rétablir la liaison

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_FCT7_REQ_040 SSS_FCT7_REQ_053
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 4
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT7_REQ_035 SSS_FCT7_REQ_096
	...	@comment: cas limite
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Couper puis rétablir la liaison 5
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_5}
	...	@comment: repris de la campagne V1
	Rejouer la séquence opérateur
	Contrôler les journaux

Lancer le scénario nominal 6
	Documentation	@requirements: SSS_FCT7_REQ_046
	...	@author: L. Petit
	...	@writingStatus: relu
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Lancer le scénario nominal 7
	Documentation	@requirements: ${exigences_cas_7}
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

Couper puis rétablir la liaison 9
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_9}
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Contrôler les journaux	${DELAI}
	Contrôler les journaux

Provoquer le cas dégradé 10
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_10}
	Provoquer le cas dégradé
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 11
	Documentation	@requirements: ${exigences_cas_11} SSS_FCT7_REQ_118
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal

Lancer le scénario nominal 12
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_12}
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}

Rejouer la séquence opérateur 13
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_13}
	...	@writingStatus: relu
	...	@comment: cas limite
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 14
	Documentation	@requirements: SSS_FCT7_REQ_096
	Contrôler les journaux
	Rejouer la séquence opérateur

Lancer le scénario nominal 15
	Documentation	@requirements: ${exigences_cas_15}
	...	@author: C. Bernard
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 16
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT7_REQ_118
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM
	Contrôler les journaux
	Contrôler les journaux	${DELAI}

Lancer le scénario nominal 17
	Documentation	@requirements: SSS_FCT7_REQ_137
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux	${DELAI}

Vérifier l'affichage de l'IHM 18
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT7_REQ_015
	...	@writingStatus: relu
	Contrôler les journaux	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
