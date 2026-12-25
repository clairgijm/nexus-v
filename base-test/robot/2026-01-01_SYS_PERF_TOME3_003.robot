*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME3_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_6}	SSS_TOME3_REQ_002, SSS_TOME3_REQ_111, SSS_TOME3_REQ_072
${exigences_cas_7}	SSS_TOME3_REQ_104
${exigences_cas_8}	SSS_TOME3_REQ_106
${exigences_cas_10}	SSS_TOME3_REQ_059
${base_cas_12}	SSS_TOME3_REQ_107
${exigences_cas_12}	${base_cas_12}
${exigences_cas_14}	SSS_TOME3_REQ_098

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_TOME3_REQ_072 SSS_TOME3_REQ_086
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé
	Provoquer le cas dégradé

Provoquer le cas dégradé 2
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME3_REQ_111
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: SSS_TOME3_REQ_024
	...	@author: L. Petit
	...	@writingStatus: validé
	Contrôler les journaux

Vérifier l'affichage de l'IHM 4
	Documentation	@requirements: SSS_TOME3_REQ_096
	...	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: cas limite
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 5
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME3_REQ_018
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 6
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_6}
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 7
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_7}
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 8
	Documentation	@author: C. Bernard
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_8}
	Provoquer le cas dégradé
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 9
	Documentation	@requirements: SSS_TOME3_REQ_033
	Contrôler les journaux

Provoquer le cas dégradé 10
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: relu
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

Couper puis rétablir la liaison 11
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_TOME3_REQ_023
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur	${DELAI}

Lancer le scénario nominal 12
	Documentation	@requirements: ${exigences_cas_12} SSS_TOME3_REQ_002
	...	@author: L. Petit
	...	@writingStatus: en cours
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 13
	Documentation	@requirements: SSS_TOME3_REQ_006
	Contrôler les journaux
	Provoquer le cas dégradé

Rejouer la séquence opérateur 14
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_14} SSS_TOME3_REQ_006
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
