*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME8_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_5}	SSS_TOME8_REQ_014
${exigences_cas_6}	SSS_TOME8_REQ_002
${base_cas_9}	SSS_TOME8_REQ_084
${exigences_cas_9}	${base_cas_9}
${exigences_cas_10}	SSS_TOME8_REQ_094
${exigences_cas_12}	SSS_TOME8_REQ_071
${exigences_cas_13}	SSS_TOME8_REQ_063

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: SSS_TOME8_REQ_066
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME8_REQ_119 SSS_TOME8_REQ_066
	...	@author: M. Moreau
	...	@writingStatus: en cours
	Lancer le scénario nominal	${DELAI}

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_TOME8_REQ_112
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Rejouer la séquence opérateur
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal

Couper puis rétablir la liaison 4
	Documentation	@requirements: SSS_TOME8_REQ_059 SSS_TOME8_REQ_102
	Contrôler les journaux
	Lancer le scénario nominal
	Couper puis rétablir la liaison

Lancer le scénario nominal 5
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_5}
	Contrôler les journaux
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 6
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_6} SSS_TOME8_REQ_071
	Contrôler les journaux	${DELAI}

Lancer le scénario nominal 7
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME8_REQ_102
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé	${DELAI}

Couper puis rétablir la liaison 8
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME8_REQ_096
	...	@comment: repris de la campagne V1
	Contrôler les journaux

Rejouer la séquence opérateur 9
	Documentation	@author: P. Durand
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_9}
	...	@comment: à rejouer après chaque livraison
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 10
	Documentation	@requirements: ${exigences_cas_10}
	...	@author: M. Moreau
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Lancer le scénario nominal

Contrôler les journaux 11
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME8_REQ_013 SSS_TOME8_REQ_002
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal
	Contrôler les journaux

Provoquer le cas dégradé 12
	Documentation	@requirements: ${exigences_cas_12}
	...	@author: P. Durand
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 13
	Documentation	@requirements: ${exigences_cas_13}
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
