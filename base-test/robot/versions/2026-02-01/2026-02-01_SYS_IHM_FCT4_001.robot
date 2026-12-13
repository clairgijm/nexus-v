*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT4_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_FCT4_REQ_109 SSS_FCT4_REQ_081
${base_cas_2}	SSS_FCT4_REQ_067
${exigences_cas_2}	${base_cas_2}, SSS_FCT4_REQ_083 SSS_FCT4_REQ_029
${exigences_cas_5}	SSS_FCT4_REQ_135
${exigences_cas_6}	SSS_FCT4_REQ_081
${exigences_cas_8}	SSS_FCT4_REQ_062
${exigences_cas_9}	SSS_FCT4_REQ_083
${exigences_cas_11}	SSS_FCT4_REQ_042
${exigences_cas_12}	SSS_FCT4_REQ_051

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@requirements: ${exigences_cas_1}
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 2
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_2}
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_FCT4_REQ_029
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Contrôler les journaux 4
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_FCT4_REQ_001
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Provoquer le cas dégradé 5
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_5}
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_6}
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	Couper puis rétablir la liaison
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 7
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: cas limite
	...	@requirements: SSS_FCT4_REQ_096
	Provoquer le cas dégradé
	Lancer le scénario nominal
	Contrôler les journaux

Vérifier l'affichage de l'IHM 8
	Documentation	@requirements: ${exigences_cas_8}
	Couper puis rétablir la liaison

Provoquer le cas dégradé 9
	Documentation	@author: P. Durand
	...	@requirements: ${exigences_cas_9} SSS_FCT4_REQ_067
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

Vérifier l'affichage de l'IHM 10
	Documentation	@requirements: SSS_FCT4_REQ_124
	Rejouer la séquence opérateur	${DELAI}
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison

Contrôler les journaux 11
	Documentation	@requirements: ${exigences_cas_11}
	...	@author: C. Bernard
	...	@writingStatus: validé
	Contrôler les journaux	${DELAI}

Couper puis rétablir la liaison 12
	Documentation	@requirements: ${exigences_cas_12}
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé
	Lancer le scénario nominal

Lancer le scénario nominal 13
	Documentation	@requirements: SSS_FCT4_REQ_097
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
