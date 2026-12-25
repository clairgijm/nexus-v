*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME2_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_TOME2_REQ_017
${exigences_cas_5}	SSS_TOME2_REQ_014
${exigences_cas_8}	SSS_TOME2_REQ_092 SSS_TOME2_REQ_053

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_TOME2_REQ_055
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}

Provoquer le cas dégradé 2
	Documentation	@requirements: ${exigences_cas_2}
	...	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: SSS_TOME2_REQ_078
	Vérifier l'affichage de l'IHM	${DELAI}
	Lancer le scénario nominal

Lancer le scénario nominal 4
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME2_REQ_052 SSS_TOME2_REQ_012
	...	@writingStatus: relu
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 5
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_5}
	...	@writingStatus: brouillon
	Provoquer le cas dégradé

Couper puis rétablir la liaison 6
	Documentation	@requirements: SSS_TOME2_REQ_024
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Rejouer la séquence opérateur 7
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME2_REQ_003 SSS_TOME2_REQ_017 SSS_TOME2_REQ_045
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 8
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_8}
	...	@writingStatus: en cours
	Contrôler les journaux	${DELAI}
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Provoquer le cas dégradé 9
	Documentation	@requirements: SSS_TOME2_REQ_053
	Lancer le scénario nominal

Lancer le scénario nominal 10
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME2_REQ_012
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 11
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME2_REQ_045
	...	@writingStatus: relu
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 12
	Documentation	@requirements: SSS_TOME2_REQ_049
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
