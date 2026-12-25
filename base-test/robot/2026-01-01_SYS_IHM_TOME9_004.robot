*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME9_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_7}	SSS_TOME9_REQ_013
${exigences_cas_9}	SSS_TOME9_REQ_144

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME9_REQ_088 SSS_TOME9_REQ_092
	...	@writingStatus: en cours
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}

Couper puis rétablir la liaison 2
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME9_REQ_094 SSS_TOME9_REQ_024
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 3
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME9_REQ_010 SSS_TOME9_REQ_118
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM	${DELAI}
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 4
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME9_REQ_034 SSS_TOME9_REQ_120
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}

Lancer le scénario nominal 5
	Documentation	@requirements: SSS_TOME9_REQ_146 SSS_TOME9_REQ_019
	...	@author: M. Moreau
	...	@writingStatus: relu
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Rejouer la séquence opérateur 6
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME9_REQ_019 SSS_TOME9_REQ_146
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Couper puis rétablir la liaison 7
	Documentation	@requirements: ${exigences_cas_7}
	...	@author: P. Durand
	...	@writingStatus: validé
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 8
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME9_REQ_114 SSS_TOME9_REQ_098 SSS_TOME9_REQ_013
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 9
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_9}
	...	@writingStatus: relu
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Contrôler les journaux 10
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: SSS_TOME9_REQ_098
	...	@comment: cas limite
	Provoquer le cas dégradé	${DELAI}
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
