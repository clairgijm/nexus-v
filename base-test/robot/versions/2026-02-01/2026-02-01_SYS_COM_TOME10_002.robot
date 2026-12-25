*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME10_002
...	@author: M. Moreau
...	@writingStatus: en cours
...	@comment: repris de la campagne V1
...	@requirements: SSS_TOME10_REQ_013, SSS_TOME10_REQ_056, SSS_TOME10_REQ_078, SSS_TOME10_REQ_102,
...	SSS_TOME10_REQ_024, SSS_TOME10_REQ_039, SSS_TOME10_REQ_037, SSS_TOME10_REQ_094,
...	SSS_TOME10_REQ_029
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms

*** Test Cases ***
Provoquer le cas dégradé 1
	Contrôler les journaux	${DELAI}
	...	requirements=SSS_TOME10_REQ_013, SSS_TOME10_REQ_056, SSS_TOME10_REQ_078

Couper puis rétablir la liaison 2
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé
	Lancer le scénario nominal	requirements=SSS_TOME10_REQ_102, SSS_TOME10_REQ_024, SSS_TOME10_REQ_039	timeout=30

Rejouer la séquence opérateur 3
	Vérifier l'affichage de l'IHM	${DELAI}
	Rejouer la séquence opérateur	${DELAI}
	...	requirements=SSS_TOME10_REQ_037,SSS_TOME10_REQ_094,SSS_TOME10_REQ_029,SSS_TOME10_REQ_078,SSS_TOME10_REQ_102,SSS_TOME10_REQ_024	timeout=30
	Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
