*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME1_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_7}	SSS_TOME1_REQ_130
${exigences_cas_8}	SSS_TOME1_REQ_091
${base_cas_10}	SSS_TOME1_REQ_008
${exigences_cas_10}	${base_cas_10}
${exigences_cas_13}	SSS_TOME1_REQ_133

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME1_REQ_067
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Contrôler les journaux

Contrôler les journaux 2
	Documentation	@requirements: SSS_TOME1_REQ_035
	...	@author: C. Bernard
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM
	Contrôler les journaux

Contrôler les journaux 3
	Documentation	@requirements: SSS_TOME1_REQ_101
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur
	Contrôler les journaux

Contrôler les journaux 4
	Documentation	@requirements: SSS_TOME1_REQ_030 SSS_TOME1_REQ_119
	...	@author: M. Moreau
	...	@writingStatus: relu
	Contrôler les journaux
	Lancer le scénario nominal
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 5
	Documentation	@requirements: SSS_TOME1_REQ_056
	...	@author: M. Moreau
	...	@writingStatus: relu
	Lancer le scénario nominal
	Rejouer la séquence opérateur	${DELAI}
	Provoquer le cas dégradé

Couper puis rétablir la liaison 6
	Documentation	@requirements: SSS_TOME1_REQ_134 SSS_TOME1_REQ_067
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 7
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_7}
	...	@writingStatus: validé
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM	${DELAI}

Couper puis rétablir la liaison 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: J. Martin
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}

Provoquer le cas dégradé 9
	Documentation	@requirements: SSS_TOME1_REQ_003
	...	@author: L. Petit
	...	@writingStatus: relu
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 10
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_10}
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 11
	Documentation	@requirements: SSS_TOME1_REQ_110 SSS_TOME1_REQ_003 SSS_TOME1_REQ_133
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Contrôler les journaux 12
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_TOME1_REQ_119
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Provoquer le cas dégradé 13
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_13}
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
