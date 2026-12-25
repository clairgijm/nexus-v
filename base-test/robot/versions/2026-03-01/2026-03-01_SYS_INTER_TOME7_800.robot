*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME7_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME7_REQ_073 SSS_TOME8_REQ_046 SSS_TOME7_REQ_103 SSS_TOME8_REQ_131
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_TOME8_REQ_058 SSS_TOME8_REQ_039 SSS_TOME8_REQ_131 SSS_TOME7_REQ_103
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
