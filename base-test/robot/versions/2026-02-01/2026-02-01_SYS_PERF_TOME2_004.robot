*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME2_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_3}	SSS_TOME2_REQ_055 SSS_TOME2_REQ_031
${exigences_cas_4}	SSS_TOME2_REQ_078
${exigences_cas_6}	SSS_TOME2_REQ_017
${base_cas_11}	SSS_TOME2_REQ_053
${exigences_cas_11}	${base_cas_11}

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: SSS_TOME2_REQ_031
	...	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Provoquer le cas dégradé
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: SSS_TOME2_REQ_012
	...	@author: C. Bernard
	...	@writingStatus: en cours
	Lancer le scénario nominal
	Provoquer le cas dégradé

Couper puis rétablir la liaison 3
	Documentation	@requirements: ${exigences_cas_3}
	Lancer le scénario nominal

Couper puis rétablir la liaison 4
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_4}
	Vérifier l'affichage de l'IHM	${DELAI}
	Contrôler les journaux

Lancer le scénario nominal 5
	Documentation	@author: C. Bernard
	...	@writingStatus: relu
	...	@requirements: SSS_TOME2_REQ_024
	Vérifier l'affichage de l'IHM	${DELAI}

Provoquer le cas dégradé 6
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_6}
	Contrôler les journaux

Couper puis rétablir la liaison 7
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME2_REQ_049
	...	@writingStatus: validé
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison

Contrôler les journaux 8
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME2_REQ_014
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 9
	Documentation	@requirements: SSS_TOME2_REQ_052 SSS_TOME2_REQ_024
	...	@author: P. Durand
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 10
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME2_REQ_003
	Contrôler les journaux

Couper puis rétablir la liaison 11
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_11} SSS_TOME2_REQ_012
	...	@writingStatus: relu
	Lancer le scénario nominal	${DELAI}

Rejouer la séquence opérateur 12
	Documentation	@requirements: SSS_TOME2_REQ_045
	Contrôler les journaux

Vérifier l'affichage de l'IHM 13
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME2_REQ_092 SSS_TOME2_REQ_049
	...	@writingStatus: brouillon
	...	@comment: à rejouer après chaque livraison
	Couper puis rétablir la liaison
	Provoquer le cas dégradé
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
