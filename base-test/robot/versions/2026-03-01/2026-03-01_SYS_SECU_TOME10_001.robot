*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME10_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_2}	SSS_TOME10_REQ_109
${exigences_cas_5}	SSS_TOME10_REQ_028,SSS_TOME10_REQ_097
${exigences_cas_7}	SSS_TOME10_REQ_006 SSS_TOME10_REQ_028
${exigences_cas_11}	SSS_TOME10_REQ_076
${exigences_cas_12}	SSS_TOME10_REQ_031

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: SSS_TOME10_REQ_041 SSS_TOME10_REQ_033
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_2} SSS_TOME10_REQ_038
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé
	Lancer le scénario nominal

Rejouer la séquence opérateur 3
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME10_REQ_049 SSS_TOME10_REQ_031
	...	@writingStatus: relu
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_TOME10_REQ_097 SSS_TOME10_REQ_039
	Contrôler les journaux
	Contrôler les journaux
	Contrôler les journaux

Couper puis rétablir la liaison 5
	Documentation	@requirements: ${exigences_cas_5}
	...	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	Lancer le scénario nominal
	Couper puis rétablir la liaison
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 6
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@requirements: SSS_TOME10_REQ_032
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 7
	Documentation	@author: C. Bernard
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_7}
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux

Rejouer la séquence opérateur 8
	Documentation	@requirements: SSS_TOME10_REQ_039
	...	@author: M. Moreau
	...	@writingStatus: relu
	Provoquer le cas dégradé

Provoquer le cas dégradé 9
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME10_REQ_064
	Couper puis rétablir la liaison

Provoquer le cas dégradé 10
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME10_REQ_069
	...	@writingStatus: validé
	Lancer le scénario nominal	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 11
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_11}
	Contrôler les journaux

Contrôler les journaux 12
	Documentation	@requirements: ${exigences_cas_12}
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM	${DELAI}
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
