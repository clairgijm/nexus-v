*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME2_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME2_REQ_083
${exigences_cas_3}	SSS_TOME2_REQ_102
${exigences_cas_5}	SSS_TOME2_REQ_117
${exigences_cas_6}	SSS_TOME2_REQ_116,SSS_TOME2_REQ_021
${exigences_cas_7}	SSS_TOME2_REQ_008
${exigences_cas_8}	SSS_TOME2_REQ_089
${exigences_cas_11}	SSS_TOME2_REQ_021

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_1}
	...	@writingStatus: en cours
	Contrôler les journaux

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME2_REQ_090 SSS_TOME2_REQ_008
	...	@author: C. Bernard
	...	@writingStatus: brouillon
	Contrôler les journaux

Couper puis rétablir la liaison 3
	Documentation	@requirements: ${exigences_cas_3}
	...	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux	${DELAI}

Rejouer la séquence opérateur 4
	Documentation	@requirements: SSS_TOME2_REQ_129
	Lancer le scénario nominal
	Contrôler les journaux

Rejouer la séquence opérateur 5
	Documentation	@requirements: ${exigences_cas_5}
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
	Documentation	@requirements: ${exigences_cas_6}
	...	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison

Lancer le scénario nominal 7
	Documentation	@requirements: ${exigences_cas_7}
	...	@author: M. Moreau
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé
	Contrôler les journaux
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 8
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_8}
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM	${DELAI}

Contrôler les journaux 9
	Documentation	@requirements: SSS_TOME2_REQ_049 SSS_TOME2_REQ_116
	Lancer le scénario nominal
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé

Couper puis rétablir la liaison 10
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_TOME2_REQ_035
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 11
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_11} SSS_TOME2_REQ_083
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 12
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME2_REQ_039
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
