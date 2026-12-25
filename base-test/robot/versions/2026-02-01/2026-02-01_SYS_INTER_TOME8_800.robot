*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME8_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME9_REQ_137
${exigences_cas_2}	SSS_TOME9_REQ_124,SSS_TOME8_REQ_034

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_1}
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Provoquer le cas dégradé 2
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_2}
	...	@comment: cas limite
	Provoquer le cas dégradé

Rejouer la séquence opérateur 3
	Documentation	@requirements: SSS_TOME9_REQ_098
	Provoquer le cas dégradé

Lancer le scénario nominal 4
	Documentation	@author: C. Bernard
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME8_REQ_034
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
