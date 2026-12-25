*** Settings ***
Documentation	@title: Fiche Robot du test SYS_PERF_TOME1_005
...	@requirements: SSS_TOME1_REQ_018, SSS_TOME1_REQ_009, SSS_TOME1_REQ_104, SSS_TOME1_REQ_042,
...	${exigences_cas_3}, SSS_TOME1_REQ_064, SSS_TOME1_REQ_015, SSS_TOME1_REQ_119,
...	SSS_TOME1_REQ_043, SSS_TOME1_REQ_075, SSS_TOME1_REQ_116, SSS_TOME1_REQ_125
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_3}	SSS_TOME1_REQ_139
${exigences_cas_7}	SSS_TOME1_REQ_075

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Couper puis rétablir la liaison	requirements=SSS_TOME1_REQ_018, SSS_TOME1_REQ_009

Lancer le scénario nominal 2
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	requirements=SSS_TOME1_REQ_104,SSS_TOME1_REQ_042,SSS_TOME1_REQ_018

Vérifier l'affichage de l'IHM 3
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_3}, SSS_TOME1_REQ_064	retries=3

Lancer le scénario nominal 4
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME1_REQ_015,SSS_TOME1_REQ_119
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

Lancer le scénario nominal 5
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison
	Contrôler les journaux	requirements=SSS_TOME1_REQ_119	timeout=30

Couper puis rétablir la liaison 6
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux	${DELAI}	requirements=SSS_TOME1_REQ_043	mode=nominal
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 7
	Lancer le scénario nominal	requirements=${exigences_cas_7}
	Couper puis rétablir la liaison
	Lancer le scénario nominal	${DELAI}

Rejouer la séquence opérateur 8
	Lancer le scénario nominal
	...	requirements=SSS_TOME1_REQ_116,SSS_TOME1_REQ_042

Provoquer le cas dégradé 9
	Contrôler les journaux
	Provoquer le cas dégradé
	...	requirements=SSS_TOME1_REQ_125, SSS_TOME1_REQ_043	timeout=30
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
