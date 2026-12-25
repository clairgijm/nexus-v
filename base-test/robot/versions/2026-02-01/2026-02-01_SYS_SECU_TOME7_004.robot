*** Settings ***
Documentation	@title: Fiche Robot du test SYS_SECU_TOME7_004
...	@author: L. Petit
...	@writingStatus: brouillon
...	@requirements: ${exigences_cas_1}, SSS_TOME7_REQ_005, SSS_TOME7_REQ_110, SSS_TOME7_REQ_004,
...	SSS_TOME7_REQ_068, SSS_TOME7_REQ_030, SSS_TOME7_REQ_023, SSS_TOME7_REQ_098,
...	SSS_TOME7_REQ_043, SSS_TOME7_REQ_034
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME7_REQ_062, SSS_TOME7_REQ_019, SSS_TOME7_REQ_004
${exigences_cas_5}	SSS_TOME7_REQ_030,SSS_TOME7_REQ_005
${exigences_cas_6}	SSS_TOME7_REQ_023
${exigences_cas_8}	SSS_TOME7_REQ_043

*** Test Cases ***
Couper puis rétablir la liaison 1
	Provoquer le cas dégradé
	Provoquer le cas dégradé	requirements=${exigences_cas_1}

Couper puis rétablir la liaison 2
	Couper puis rétablir la liaison	requirements=SSS_TOME7_REQ_005, SSS_TOME7_REQ_110
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 3
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME7_REQ_004	mode=nominal

Rejouer la séquence opérateur 4
	Vérifier l'affichage de l'IHM	${DELAI}
	Provoquer le cas dégradé
	...	requirements=SSS_TOME7_REQ_068

Provoquer le cas dégradé 5
	Rejouer la séquence opérateur	${DELAI}
	...	requirements=${exigences_cas_5}
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
	Rejouer la séquence opérateur	${DELAI}	requirements=${exigences_cas_6}

Couper puis rétablir la liaison 7
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME7_REQ_098

Vérifier l'affichage de l'IHM 8
	Lancer le scénario nominal	requirements=${exigences_cas_8}
	Vérifier l'affichage de l'IHM	${DELAI}
	Lancer le scénario nominal

Contrôler les journaux 9
	Rejouer la séquence opérateur
	Lancer le scénario nominal	requirements=SSS_TOME7_REQ_034,SSS_TOME7_REQ_068

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
