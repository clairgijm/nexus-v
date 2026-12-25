*** Settings ***
Documentation	@title: Fiche Robot du test SYS_SECU_TOME4_003
...	@requirements: SSS_TOME4_REQ_131, SSS_TOME4_REQ_078, SSS_TOME4_REQ_018, ${exigences_cas_4},
...	SSS_TOME4_REQ_027, SSS_TOME4_REQ_097, SSS_TOME4_REQ_083, SSS_TOME4_REQ_024,
...	SSS_TOME4_REQ_023
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_4}	SSS_TOME4_REQ_083
${exigences_cas_7}	SSS_TOME4_REQ_024

*** Test Cases ***
Rejouer la séquence opérateur 1
	Contrôler les journaux
	...	requirements=SSS_TOME4_REQ_131
	Contrôler les journaux

Provoquer le cas dégradé 2
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME4_REQ_078
	Contrôler les journaux

Rejouer la séquence opérateur 3
	Couper puis rétablir la liaison
	Lancer le scénario nominal	requirements=SSS_TOME4_REQ_018	mode=nominal

Couper puis rétablir la liaison 4
	Rejouer la séquence opérateur	requirements=${exigences_cas_4}	retries=3
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 5
	Lancer le scénario nominal	${DELAI}	requirements=SSS_TOME4_REQ_027, SSS_TOME4_REQ_078
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 6
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME4_REQ_097, SSS_TOME4_REQ_083
	Couper puis rétablir la liaison

Contrôler les journaux 7
	Rejouer la séquence opérateur	requirements=${exigences_cas_7}

Vérifier l'affichage de l'IHM 8
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME4_REQ_023	mode=nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
