*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME8_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME9_REQ_137

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_TOME8_REQ_034
    Contrôler les journaux

Provoquer le cas dégradé 2
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME9_REQ_098 SSS_TOME9_REQ_137
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @requirements: ${exigences_cas_3}
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
