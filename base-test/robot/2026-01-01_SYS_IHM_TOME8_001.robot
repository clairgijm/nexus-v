*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME8_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME8_REQ_131
${exigences_cas_4}	SSS_TOME8_REQ_063
${base_cas_6}	SSS_TOME8_REQ_066
${exigences_cas_6}	${base_cas_6}, SSS_TOME8_REQ_131
${exigences_cas_8}	SSS_TOME8_REQ_071
${exigences_cas_9}	SSS_TOME8_REQ_084
${exigences_cas_10}	SSS_TOME8_REQ_002
${exigences_cas_11}	SSS_TOME8_REQ_014
${base_cas_12}	SSS_TOME8_REQ_096
${exigences_cas_12}	${base_cas_12}
${exigences_cas_13}	SSS_TOME8_REQ_013
${base_cas_14}	SSS_TOME8_REQ_094
${exigences_cas_14}	${base_cas_14}

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: ${exigences_cas_1}
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 2
	Documentation	@requirements: SSS_TOME8_REQ_102
	...	@author: C. Bernard
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

Contrôler les journaux 3
	Documentation	@requirements: SSS_TOME8_REQ_059
	...	@author: C. Bernard
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	Lancer le scénario nominal

Rejouer la séquence opérateur 4
	Documentation	@author: P. Durand
	...	@requirements: ${exigences_cas_4}
	...	@writingStatus: en cours
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Provoquer le cas dégradé 5
	Documentation	@requirements: SSS_TOME8_REQ_112
	Lancer le scénario nominal
	Couper puis rétablir la liaison	${DELAI}

Couper puis rétablir la liaison 6
	Documentation	@requirements: ${exigences_cas_6}
	Provoquer le cas dégradé

Lancer le scénario nominal 7
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME8_REQ_119 SSS_TOME8_REQ_063
	...	@writingStatus: brouillon
	Lancer le scénario nominal
	Couper puis rétablir la liaison	${DELAI}

Provoquer le cas dégradé 8
	Documentation	@requirements: ${exigences_cas_8}
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 9
	Documentation	@author: C. Bernard
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_9}
	Provoquer le cas dégradé

Rejouer la séquence opérateur 10
	Documentation	@requirements: ${exigences_cas_10}
	Provoquer le cas dégradé

Lancer le scénario nominal 11
	Documentation	@requirements: ${exigences_cas_11}
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 12
	Documentation	@requirements: ${exigences_cas_12} SSS_TOME8_REQ_112
	...	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

Couper puis rétablir la liaison 13
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_13}
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Contrôler les journaux	${DELAI}
	Contrôler les journaux

Vérifier l'affichage de l'IHM 14
	Documentation	@requirements: ${exigences_cas_14} SSS_TOME8_REQ_013
	Contrôler les journaux
	Provoquer le cas dégradé
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
