*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT6_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${base_cas_1}    SSS_FCT6_REQ_020
${exigences_cas_1}    ${base_cas_1}, SSS_FCT6_REQ_038 SSS_FCT6_REQ_059
${exigences_cas_3}    SSS_FCT6_REQ_085,SSS_FCT6_REQ_023,SSS_FCT6_REQ_090,SSS_FCT6_REQ_112

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_1} SSS_FCT6_REQ_114 SSS_FCT6_REQ_090 SSS_FCT6_REQ_046
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT6_REQ_073 SSS_FCT6_REQ_031 SSS_FCT6_REQ_092 SSS_FCT6_REQ_046 SSS_FCT6_REQ_038
    Contrôler les journaux

Rejouer la séquence opérateur 3
    Documentation    @requirements: ${exigences_cas_3} SSS_FCT6_REQ_092
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
