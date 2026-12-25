*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME7_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_TOME7_REQ_117
${exigences_cas_2}	SSS_TOME7_REQ_115
${exigences_cas_7}	SSS_TOME7_REQ_086
${exigences_cas_8}	SSS_TOME7_REQ_045
${base_cas_10}	SSS_TOME7_REQ_078
${exigences_cas_10}	${base_cas_10}, SSS_TOME7_REQ_044, SSS_TOME7_REQ_113
${exigences_cas_12}	SSS_TOME7_REQ_013

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_1} SSS_TOME7_REQ_077
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Contrôler les journaux
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

Lancer le scénario nominal 2
	Documentation	@requirements: ${exigences_cas_2}
	...	@author: M. Moreau
	...	@writingStatus: en cours
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison	${DELAI}

Rejouer la séquence opérateur 3
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME7_REQ_097
	...	@comment: repris de la campagne V1
	Contrôler les journaux	${DELAI}

Couper puis rétablir la liaison 4
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME7_REQ_113
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: SSS_TOME7_REQ_044
	Contrôler les journaux
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 6
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@requirements: SSS_TOME7_REQ_036
	Contrôler les journaux
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 7
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_7} SSS_TOME7_REQ_099
	...	@writingStatus: validé
	Lancer le scénario nominal

Contrôler les journaux 8
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	...	@requirements: ${exigences_cas_8}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 9
	Documentation	@requirements: SSS_TOME7_REQ_099
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 10
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_10}
	Rejouer la séquence opérateur	${DELAI}

Lancer le scénario nominal 11
	Documentation	@requirements: SSS_TOME7_REQ_077
	Provoquer le cas dégradé

Provoquer le cas dégradé 12
	Documentation	@requirements: ${exigences_cas_12}
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
