*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME1_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_TOME1_REQ_054
${exigences_cas_2}	SSS_TOME1_REQ_124
${exigences_cas_4}	SSS_TOME1_REQ_089
${exigences_cas_6}	SSS_TOME1_REQ_080
${exigences_cas_8}	SSS_TOME1_REQ_105
${exigences_cas_9}	SSS_TOME1_REQ_038

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_1}
	...	@comment: cas limite
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Provoquer le cas dégradé 2
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_2}
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 3
	Documentation	@requirements: SSS_TOME1_REQ_033
	...	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal	${DELAI}
	Contrôler les journaux

Couper puis rétablir la liaison 4
	Documentation	@requirements: ${exigences_cas_4}
	Provoquer le cas dégradé	${DELAI}

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: SSS_TOME1_REQ_123 SSS_TOME1_REQ_095
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
	Documentation	@requirements: ${exigences_cas_6} SSS_TOME1_REQ_122
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Contrôler les journaux 7
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME1_REQ_095
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 8
	Documentation	@requirements: ${exigences_cas_8}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM

Contrôler les journaux 9
	Documentation	@requirements: ${exigences_cas_9}
	...	@author: C. Bernard
	...	@writingStatus: en cours
	Contrôler les journaux
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 10
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_122 SSS_TOME1_REQ_123
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Provoquer le cas dégradé
	Contrôler les journaux

Lancer le scénario nominal 11
	Documentation	@requirements: SSS_TOME1_REQ_045
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal	${DELAI}
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
