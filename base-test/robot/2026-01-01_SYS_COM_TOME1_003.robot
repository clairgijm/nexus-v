*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME1_003
...	@requirements: SSS_TOME1_REQ_062, SSS_TOME1_REQ_096, SSS_TOME1_REQ_047, ${exigences_cas_3},
...	SSS_TOME1_REQ_084, SSS_TOME1_REQ_109, ${exigences_cas_6}, SSS_TOME1_REQ_087,
...	SSS_TOME1_REQ_023, ${exigences_cas_9}, SSS_TOME1_REQ_011
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${base_cas_2}	SSS_TOME1_REQ_047
${exigences_cas_2}	${base_cas_2}
${exigences_cas_3}	SSS_TOME1_REQ_093
${exigences_cas_6}	SSS_TOME1_REQ_010
${exigences_cas_9}	SSS_TOME1_REQ_023

*** Test Cases ***
Provoquer le cas dégradé 1
	Lancer le scénario nominal
	Couper puis rétablir la liaison	requirements=SSS_TOME1_REQ_062, SSS_TOME1_REQ_096	mode=nominal

Provoquer le cas dégradé 2
	Lancer le scénario nominal	${DELAI}
	...	requirements=${exigences_cas_2}	timeout=30
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison	${DELAI}

Vérifier l'affichage de l'IHM 3
	Contrôler les journaux	requirements=${exigences_cas_3}
	Couper puis rétablir la liaison

Contrôler les journaux 4
	Lancer le scénario nominal
	...	requirements=SSS_TOME1_REQ_084

Rejouer la séquence opérateur 5
	Provoquer le cas dégradé
	Contrôler les journaux	requirements=SSS_TOME1_REQ_109	retries=3

Lancer le scénario nominal 6
	Vérifier l'affichage de l'IHM	${DELAI}
	...	requirements=${exigences_cas_6}	timeout=30
	Vérifier l'affichage de l'IHM	${DELAI}

Lancer le scénario nominal 7
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	requirements=SSS_TOME1_REQ_087

Rejouer la séquence opérateur 8
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME1_REQ_096,SSS_TOME1_REQ_023,SSS_TOME1_REQ_087

Rejouer la séquence opérateur 9
	Rejouer la séquence opérateur	requirements=${exigences_cas_9}

Lancer le scénario nominal 10
	Lancer le scénario nominal
	Rejouer la séquence opérateur	${DELAI}	requirements=SSS_TOME1_REQ_011	retries=3
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
