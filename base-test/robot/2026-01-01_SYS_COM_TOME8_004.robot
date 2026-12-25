*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME8_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${base_cas_1}	SSS_TOME8_REQ_033
${exigences_cas_1}	${base_cas_1}
${exigences_cas_2}	SSS_TOME8_REQ_022 SSS_TOME8_REQ_001
${exigences_cas_3}	SSS_TOME8_REQ_050
${exigences_cas_4}	SSS_TOME8_REQ_038
${exigences_cas_5}	SSS_TOME8_REQ_020,SSS_TOME8_REQ_111,SSS_TOME8_REQ_050
${exigences_cas_6}	SSS_TOME8_REQ_060
${exigences_cas_10}	SSS_TOME8_REQ_035,SSS_TOME8_REQ_071
${exigences_cas_11}	SSS_TOME8_REQ_101 SSS_TOME8_REQ_033

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@requirements: ${exigences_cas_1} SSS_TOME8_REQ_014
	...	@author: L. Petit
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Vérifier l'affichage de l'IHM	${DELAI}
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux

Contrôler les journaux 2
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_2}
	Rejouer la séquence opérateur
	Contrôler les journaux

Couper puis rétablir la liaison 3
	Documentation	@requirements: ${exigences_cas_3} SSS_TOME8_REQ_064
	...	@author: M. Moreau
	...	@writingStatus: validé
	Provoquer le cas dégradé

Contrôler les journaux 4
	Documentation	@requirements: ${exigences_cas_4} SSS_TOME8_REQ_090
	Couper puis rétablir la liaison

Lancer le scénario nominal 5
	Documentation	@requirements: ${exigences_cas_5}
	...	@author: C. Bernard
	...	@writingStatus: relu
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison

Lancer le scénario nominal 6
	Documentation	@requirements: ${exigences_cas_6} SSS_TOME8_REQ_130
	...	@author: C. Bernard
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	Provoquer le cas dégradé

Rejouer la séquence opérateur 7
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME8_REQ_065 SSS_TOME8_REQ_001
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM
	Contrôler les journaux
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 8
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME8_REQ_089 SSS_TOME8_REQ_090
	Contrôler les journaux
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}

Lancer le scénario nominal 9
	Documentation	@requirements: SSS_TOME8_REQ_071
	Rejouer la séquence opérateur

Contrôler les journaux 10
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: brouillon
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison
	Contrôler les journaux	${DELAI}

Vérifier l'affichage de l'IHM 11
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_11}
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
