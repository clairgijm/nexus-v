*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT4_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_FCT4_REQ_097
${exigences_cas_2}	SSS_FCT4_REQ_096
${exigences_cas_8}	SSS_FCT4_REQ_109
${exigences_cas_9}	SSS_FCT4_REQ_051
${exigences_cas_10}	SSS_FCT4_REQ_062
${exigences_cas_11}	SSS_FCT4_REQ_001

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_1}
	...	@writingStatus: relu
	Rejouer la séquence opérateur	${DELAI}
	Provoquer le cas dégradé

Lancer le scénario nominal 2
	Documentation	@requirements: ${exigences_cas_2}
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 3
	Documentation	@author: P. Durand
	...	@requirements: SSS_FCT4_REQ_067
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

Contrôler les journaux 4
	Documentation	@requirements: SSS_FCT4_REQ_042
	Lancer le scénario nominal
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM	${DELAI}

Couper puis rétablir la liaison 5
	Documentation	@requirements: SSS_FCT4_REQ_124 SSS_FCT4_REQ_097
	Contrôler les journaux
	Provoquer le cas dégradé

Lancer le scénario nominal 6
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_FCT4_REQ_083 SSS_FCT4_REQ_135
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT4_REQ_135 SSS_FCT4_REQ_096
	...	@writingStatus: en cours
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison

Contrôler les journaux 8
	Documentation	@requirements: ${exigences_cas_8}
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 9
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_9}
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Provoquer le cas dégradé	${DELAI}

Vérifier l'affichage de l'IHM 10
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_10}
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 11
	Documentation	@requirements: ${exigences_cas_11}
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
