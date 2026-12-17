#include "LH3DSmoke.h"
#include "LH3DObject.h"
#include "LH3DMeshedObject.h"

bool32_t LH3DObject::IsComplex()
{
	return false;
}

bool32_t LH3DObject::IsAnimated()
{
	return false;
}

bool32_t LH3DObject::IsHDO()
{
	return false;
}

void LH3DObject::SetHDO() {}

bool32_t LH3DObject::IsMorphWithLand()
{
	return false;
}

bool32_t LH3DObject::IsStaticMorphable() const
{
	return false;
}

bool32_t LH3DObject::IsTemple()
{
	return false;
}

bool32_t LH3DObject::IsChangedSize()
{
	return false;
}

void LH3DObject::SetTempleLife(float life) {}

LH3DMesh* LH3DObject::GetTempleEntrance()
{
	return NULL;
}

bool32_t LH3DObject::ProcessAlignement()
{
	return false;
}

void LH3DObject::SetStage(float stage) {}

float LH3DObject::GetStage()
{
	return 0.5f;
}

void LH3DObject::SetNasty(float nasty) {}

float LH3DObject::GetNasty()
{
	return 0.5f;
}

void LH3DObject::InitTemple(LHPoint* point, float percent_built) {}

void LH3DObject::SetPaper(bool32_t paper) {}

bool32_t LH3DObject::IsPaper()
{
	return false;
}

void LH3DObject::DrawPartialyBuilt(float built) {}

void LH3DObject::DrawSpecialLight(float time, unsigned long special_color) {}

void LH3DObject::DrawExtraMetric() {}

void LH3DObject::DrawTextureShadow32x32(SubCollideDataRender* collide, SRTextured* rasterizer, TShadowInfo* shadow) {}

bool32_t LH3DObject::GetExtraPos(long index, LHMatrix* matrix)
{
	return false;
}

bool32_t LH3DObject::GetNewEP(long index, long type, LHMatrix* matrix)
{
	return false;
}

long LH3DObject::HowManyNewEp(long type)
{
	return 0L;
}
