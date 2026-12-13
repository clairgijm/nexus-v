*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT10_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT10_REQ_047, SSS_FCT10_REQ_082, SSS_FCT10_REQ_030, SSS_FCT10_REQ_023
${exigences_cas_3}    SSS_FCT10_REQ_104, SSS_FCT10_REQ_015

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT10_REQ_054 SSS_FCT10_REQ_002 SSS_FCT10_REQ_010 SSS_FCT10_REQ_102 SSS_FCT10_REQ_015 SSS_FCT10_REQ_082
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Contrôler les journaux 2
    Documentation    @requirements: ${exigences_cas_2}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Lancer le scénario nominal 3
    Documentation    @requirements: ${exigences_cas_3} SSS_FCT10_REQ_085 SSS_FCT10_REQ_054
    Lancer le scénario nominal
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
