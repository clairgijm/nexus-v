*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT9_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT9_REQ_013
${exigences_cas_4}    SSS_FCT10_REQ_079

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_FCT10_REQ_085
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: ${exigences_cas_2}
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_FCT9_REQ_104 SSS_FCT10_REQ_079
    ...    @author: L. Petit
    ...    @writingStatus: en cours
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 4
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: validé
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
