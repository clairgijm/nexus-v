*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME7_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME7_REQ_110
${exigences_cas_3}	SSS_TOME7_REQ_068
${exigences_cas_4}	SSS_TOME7_REQ_043
${exigences_cas_5}	SSS_TOME7_REQ_005
${exigences_cas_6}	SSS_TOME7_REQ_030,SSS_TOME7_REQ_098
${exigences_cas_8}	SSS_TOME7_REQ_034
${exigences_cas_10}	SSS_TOME7_REQ_023
${base_cas_11}	SSS_TOME7_REQ_019
${exigences_cas_11}	${base_cas_11}

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: ${exigences_cas_1}
	...	@author: C. Bernard
	...	@writingStatus: en cours
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME7_REQ_062
	Provoquer le cas dégradé

Couper puis rétablir la liaison 3
	Documentation	@requirements: ${exigences_cas_3}
	...	@author: C. Bernard
	...	@writingStatus: validé
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

Contrôler les journaux 4
	Documentation	@requirements: ${exigences_cas_4}
	Lancer le scénario nominal

Lancer le scénario nominal 5
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_5}
	...	@comment: repris de la campagne V1
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Provoquer le cas dégradé 6
	Documentation	@requirements: ${exigences_cas_6}
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Rejouer la séquence opérateur 7
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME7_REQ_098 SSS_TOME7_REQ_004 SSS_TOME7_REQ_019
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: L. Petit
	...	@writingStatus: en cours
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Provoquer le cas dégradé 9
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_TOME7_REQ_004
	Rejouer la séquence opérateur
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 10
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_10}
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Provoquer le cas dégradé 11
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_11}
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
