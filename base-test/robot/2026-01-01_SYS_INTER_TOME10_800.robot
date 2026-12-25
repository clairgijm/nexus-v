*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME10_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME1_REQ_042

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_1}
    ...    @comment: cas limite
    Lancer le scénario nominal
    Lancer le scénario nominal
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
